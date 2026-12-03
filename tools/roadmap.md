# Toolkit engineering priorities

These projects use existing mathematical results. A project is complete when someone can submit a fresh subject or claim through the documented entry point, inspect the resulting figure, and replay its evidence against their input. The [research frontier](../docs/research/README.md) tracks the broader theorems.

## 1. Derive an editable view from a finite subject and task

Give the designer one place to specify states, named partial operations and observations. Let them ask which distinctions must remain visible to read the observations after any sequence of operations, including whether an operation is enabled. Derive the coarsest stable partition, use its classes as the target of the linked view, and let the user select an original state or a whole class. For two states that must remain separate, show an observation or a sequence of operations that reveals the difference. Distinguishability and minimality concern this task. Other tasks can require other drawings of the same subject.

The finite solvers already compute task-sufficient partitions. The linked-view engine already checks whole executions and renders selections, fibres and edits. The engineering work is to pass the actual derived projection to that renderer through the design command and check the answers against the designer’s original brief. [Task-conditioned synthesis](engines/task_carrier_synthesis/README.md) · [Linked witness views](engines/linked_witness_views/README.md)

**Acceptance test.** Supply four unnamed states in a successor cycle, a mark on alternating states, and the task of reading that mark after any number of steps. The generated view has two states with a toggle between them. Change only the mark to select one state. The new view needs four positions because the distance to the next marked state distinguishes each one. Require a playable distinguishing sequence, unchanged answers after renaming, and a second input where enabledness alone separates two states. The author supplies no target set, projection or coordinates.

## 2. Compare the diagrams the user actually sees

Generate or accept two depictions of the same task. For a supported subset of the toolkit’s SVG output, read the final mark geometry, labels, transforms and clipping. Use the renderer’s correspondence between marks and source objects to test which visible relations support an inference. Let the designer select a judgment and see the evidence, an incidental cue, or an example where the cue misleads. Report comparisons under stated reading operations and resolution. Keep alternatives when neither wins on all requested measures.

The spatial-quality engine measures warrant and inspection costs once it receives a scene and the available observations. The missing connection is from the rendered figure to those observations. [Spatial-quality engine](engines/spatial_quality/README.md) · [Diagram quality across media](../docs/domain-problems/diagram-quality.md)

**Acceptance test.** In a drawing of a finite relation, change the layout so two unrelated edges cross. The comparison locates the crossing and verifies that the intended incidences stayed fixed. In a wire-free proof, vary a legal placement so an accidental alignment disappears while the relation used in the proof survives. Then hide or clip a mark essential to the claimed visual inference. The mathematical result stays true, but the affected display must lose credit for showing its evidence. A table of scores alone cannot pass these tests.

## 3. Make a proof or counterexample inspectable in the original subject

Starting from one source claim or reading task, display the particular states, marks and hypotheses on which the result depends. Begin with the continuous reading comparison, which produces checked reports and source-to-chart maps. Show the actual viewing window and link a point in chart coordinates back to its source values. For a supported proof construction, let the user select a proof step, see the marks and premises it uses, and inspect what happens after changing a parameter. Report separately whether a construction becomes undefined, a claim becomes false, or the search is inconclusive. [Continuous reading comparison](../docs/domain-problems/carrier-readings.md) · [Proof repair](engines/dynamic_proof_repair/README.md)

**Acceptance test.** On the calibration curve, selecting a collision must reveal two different settings with the same loss. Narrow the window to one branch. The old witness must disappear, and the display must preserve the checker’s inconclusive verdict for the bounded inverse search. For a proof, test an edit that preserves the displayed justification and another that invalidates a step. In each case the user must be able to inspect the reason in the original variables.

The first project supplies a useful finite design route on its own. The second can start with existing rendered figures. The calibration example gives the third a small, independently shippable first release.
