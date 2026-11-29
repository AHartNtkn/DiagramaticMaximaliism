# Formulating a problem for a fixed domain

Use the entries relevant to a single mathematical task. A useful opening sentence is “For every ___, can a user ___ by ___ while preserving ___?” Specify who chooses each item in the blanks. A geometry supplied with the input, a geometry synthesized once for all inputs, and one chosen anew for each input give different questions.

| Specify | What to write in the request |
| --- | --- |
| Domain and use | Theory or structure family, encodings and promises, size parameter, mathematical task and what a user would do on one concrete instance. |
| State and equality | Objects or proofs, partial states, boundaries and labels, observable equivalence, symmetries and the distinctions the task must retain. |
| Admissible geometry | Carriers, components, local operations, allowed deformations and hidden information. Define these independently of the construction being sought. |
| Observation or command | What the reader can compute, what the user can change, what counts as one move, what happens elsewhere, and any required undo or continuity law. |
| Visual proof, when relevant | Which construction makes the conclusion follow, what geometric inference can the reader use, and how does it apply throughout the hypotheses? Say whether the construction is supplied or must be discovered. [Proof examples](visual-proofs.md) |
| Diagram quality | Which features will stand out, which readings do they support, and what must a reader look past? Compare another adequate depiction on a stated task. Give a counterfactual change, an observable cost or a limit on what can be concluded. [Worked proof](diagram-quality.md) |
| Target and scope | Write the correspondence or equation, its quantifiers, obligations on legal inputs and invalid commands, and the cost model if a budget matters. |
| Discriminating tests | Give a construction that passes and a failure or contrasting specification. Explain what would go wrong in the interface if the distinction were ignored. |
| Evidence and finish | Cite the closest theorem with its hypotheses. Name the remaining obligation and what will settle it, such as an algorithm with an impossibility certificate on negative inputs, a classification, or a proof that the requested solver cannot exist. |

For example, “show which links are possible” could mean testing one pair on an empty proof, testing it with all the user's current commitments, or offering a sequence of edits between two finished proofs. Give the chosen inputs and output explicitly. A template filled in with a theorem that already meets them is a design decision ready to use. [Catalogue](README.md) · [Worked examples](examples.md)
