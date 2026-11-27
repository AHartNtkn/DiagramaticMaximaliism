# Q13-request-01 · When do edits across partial views admit a coherent lift to the underlying state?

Several diagrams may display different projections of a shared mathematical object. An edit can fix everything visible across the diagrams while admitting several updates to hidden state. A sequence of visible edits that returns to its starting display can then change the object invisibly. Characterize when one can rule out this drift while preserving all declared edits and symmetries.

## Input and laws

Let S be a nonempty finite set of semantic states. Supply a finite list of views vᵢ:S→Vᵢ and let D be the image of their joint observation v. Supply a finite undirected graph on D. Each edge is an allowed elementary visible edit, available in both directions. For each oriented edge d→e give an allowed relation R_de between the fibres S_d and S_e, with R_ed the converse. These relations encode mathematical constraints on changing hidden data. A finite group G acts by permutations of states and displays, preserving v, edges, and all allowed relations. All sets, edges, allowed pairs and group elements with their actions are supplied explicitly.

A solution chooses for each oriented edge an update U_de:S_d→S_e whose graph lies in R_de. Following the reverse edit must undo the update. Updates along any two paths with the same endpoints must give the same function, including comparison with the empty path. Require U_(gd,ge)(gs)=gU_de(s). After an edit, every view is read from the resulting state. Components may be treated independently except where the group exchanges them.

## Requested result

Give a structural necessary-and-sufficient criterion and an effective construction or obstruction for **all** these finite inputs. Express the criterion using the supplied fibres, constraints and symmetries; derive it in both directions. Determine the decision complexity for the explicit input encoding, with matching upper and lower bounds or a precise account of the gap. Mere enumeration of candidate update functions establishes decidability and leaves the structural and complexity obligations open.

Recover the unconstrained case with trivial symmetry. Determine whether equal fibre sizes and an allowed perfect matching on each edge suffice in the presence of cycles. Give explicit witnesses for any additional obstruction. Also exhibit or rule out an instance with coherent updates before imposing symmetry and none afterward. Compare the result with the get/put laws of well-behaved lenses and path lifting in graph coverings. Explain which conditions account for admissible hidden transitions and global path independence. [Foster et al., *Combinators for Bidirectional Tree Transformations*](https://doi.org/10.1145/1232420.1232424)

The classification would decide when a proposed collection of partial diagrams supports deterministic, reversible editing from the visible edit graph alone together with the supplied state constraints. An obstruction identifies a precise reason to expose extra state, restrict edits or retain the edit history.
