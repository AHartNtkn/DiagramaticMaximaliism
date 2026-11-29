# Q02 · Which free calculi admit a uniform geometric comparison?

[Research index](../README.md) · [Original formulation](../../InitialDump/FirstConvo.md#L1627)

For fixed structural theory and fixed boundaries, free coherence extends by quotienting by parallel presentation equations. Symmetric monoidal presentations give a positive family. [Researcher response](../../InitialDump/ResearcherNote1.md)

## Fixed comparison

Use the calculus of regular molecules in the directed-complex formalism of Hadžihasanović and Kessler. Keep their definitions of regularity, molecule, regular map and boundary gluing throughout. The input X is a finite regular directed complex with labelled atoms and formulas for their source and target boundaries in the attached generators, in dimensions at most four. Use inputs for which these attachment formulas define a strict polygraph with the indicated atoms as its generators. [Directed complexes and the geometric obstruction](https://arxiv.org/abs/2408.16775)

The source is the free strict category on these generators and attachments, with only the strict categorical identities and interchange. The target consists of the cells of Mol/X in dimensions zero through four, with the composition, identities and equality of the molecular category. Truncate by forgetting higher cells. The desired comparison sends each generator to its own labelled atom and each composite to its gluing. Use the native equality of cells in the geometric construction. The fixed-boundary quotient extension for extra equations concerns a later stage.

## Research prompt

Find a decidable sufficient condition on this input for the comparison to be well defined and to preserve gluing. It must send the indicated boundary attachments to the actual boundaries and induce a bijection of the dimension-k cells with any fixed source and target, for 1 ≤ k ≤ 4 (with the given identification of objects). Prove the comparison claim for every input accepted by the condition. Give an algorithm on the finite input and prove termination. A condition stated as an unrestricted search over all boundary cells fails the decidability requirement without a finite decision procedure.

Give the finite complex and derivation for one accepted input with a genuine four-dimensional generator and a non-frame-acyclic molecule mapping into the complex. Specify the molecule and exhibit the failure of frame-acyclicity. This benchmark fixes the scope of the proposed extension of the usual sufficient condition. Analyze the four-dimensional obstruction in the cited geometric calculation (the construction with two layerings whose composites remain distinct under strict interchange). Reconstruct its two endpoint composites, stating whether their difference is visible in the fixed comparison, and explain why your calculation of the input condition is consistent with this outcome. A proof that no fixed-boundary comparison can handle any input satisfying the proposed one-molecule obstruction would also settle the benchmark. A calculation of a single known negative case alone is partial.

For a result established in the literature, give the theorem and prove that its hypotheses and scope cover the fixed target. State which obligations remain for any partial answer.
