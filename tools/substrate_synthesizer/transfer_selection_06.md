# Prospective transfer 06: the tetrahedral quandle

Selected at: 2026-11-30T21:28:39.232527+00:00

Frozen implementation aggregate SHA-256: `901958988d91dc07bc59ae76377dbb9f8aa163dfe72dceea6d72fe00769154ca`
Freeze creation: `2026-11-30T21:22:45.459594+00:00`; verified 38 frozen files before selection.

## Fixed subject

Let A4 act on {0,1,2,3} by even permutations. Let C be the conjugacy class in A4 of the cycle (0 1 2). Its four elements are the elements of the selected finite quandle. Define the binary operation x ▷ y = y^{-1} x y, with permutation composition applied right to left. Only the four-element set C and the full table of this operation will be supplied to the synthesizer. A4 and its multiplication table will not be supplied.

This subject was chosen for the quandle axioms (idempotence, bijective right translations, right self-distributivity) and the finite coloring equations obtained from crossings in knot diagrams. Its operation has no two-sided identity, so this is not a loop. The input is not a ring, topology, edit graph, cyclic group, S3, or category. The group used to define the operation is not itself the selected subject.

The input will have one four-element sort and one total binary operation, giving 4! = 24 possible sort renumberings, within the stated bounds. Element, sort, operation, variable, and task labels will be opaque. Tasks will test the three quandle axioms, selected comparison identities, right-translation cycles, and finite cyclic crossing equations. Exact task answers and an independent permutation-based evaluator will be committed before any engine run.

## Blindness and commitment

Before making this selection I read only SCHEMA.md and freeze.json and ran the documented freeze verification command. I did not read the synthesizer, detectors, carriers, checker, development inputs, or any synthesized results. The independently selected category transfer and its outcomes have not been provided to me; I was told only to exclude categories to ensure distinctness. This subject is fixed for this trial and will not be replaced after observing engine output.
