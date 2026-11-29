# Formulating a problem for a fixed domain

For a discovery brief, begin with “Given this subject, what should someone be able to see, infer, or do?” State the mathematical success condition before specifying how a picture might meet it. Ask for a construction of a representation and an account of why it works. A candidate view qualifies when its interpretation and operations support that task. If the lesson itself prescribes a medium or gesture, record that as input and identify the design choices still to be made.

| Specify | What to specify |
| --- | --- |
| Domain and use | Theory or structure family, encodings and promises, size parameter, mathematical task and what a user would do on one concrete instance. |
| State and equality | Objects or proofs, partial states, boundaries and labels, observable equivalence, symmetries and the distinctions the task must retain. |
| Geometry and interpretation | Which constraints come from the task or the available display? Which kinds of marks, arrangements, movements and meanings should the toolkit derive? Identify the source of each consequential choice in the result. |
| Observation or command | What the reader can compute, what the user can change, what counts as one move, what happens elsewhere, and any required undo or continuity law. |
| Visual proof, when relevant | Which construction makes the conclusion follow, what geometric inference can the reader use, and how does it apply throughout the hypotheses? Say whether the construction is supplied or must be discovered. [Proof examples](visual-proofs.md) |
| Diagram quality | Which features will stand out, which readings do they support, and what must a reader look past? Compare another adequate depiction on a stated task. Give a counterfactual change, an observable cost or a limit on what can be concluded. [Worked proof](diagram-quality.md) |
| Target and scope | Write the correspondence or equation, its quantifiers, obligations on legal inputs and invalid commands, and the cost model if a budget matters. |
| Discriminating tests | Give a construction that passes and a failure or contrasting specification. Explain what would go wrong in the interface if the distinction were ignored. |
| Evidence and finish | Cite the closest theorem with its hypotheses. State what the designer can construct or check at the end. If that guarantee is impossible, identify the relevant obstruction and any construction still available under the given hypotheses. |

For example, “show which links are possible” could mean testing one pair on an empty proof, testing it with all the user's current commitments, or offering a sequence of edits between two finished proofs. Give the chosen inputs and output explicitly. A template filled in with a theorem that already meets them is a design decision ready to use. [Domain design guide](README.md) · [Worked interface decisions](examples.md) · [Reachability and witness checking](mixing/README.md)
