# Derive assertions by following native actions

Give a deterministic subject with an old observation. Two specimens that look identical now can respond differently to a later action. The method derives the coarsest partition that gives the same observation after *every* future word, and finds a distinguishing action sequence for each pair of different classes. Reading a class lets the reader predict an outcome from a fresh specimen and a fresh continuation.

From the repository root, run

```sh
python3 tools/dm.py run continuation_assertions examples/words.json /tmp/word-classes.json --html /tmp/word-classes.html
python3 tools/dm.py check continuation_assertions examples/words.json /tmp/word-classes.json
python3 tools/engines/continuation_assertions/workbench.py read tools/engines/continuation_assertions/examples/words.json /tmp/word-classes.json tools/engines/continuation_assertions/examples/take.json
```

Open the HTML and select `aba`. Apply `a` and then `b`. A histogram alone allows failure or a remaining single `a`. The new reading licenses the latter and exposes the native path through `ba`. Change the source's removal rule to `first-matching` and recompile. Histograms now determine all future readings. Each result includes the native tables, partition, quotient actions and words that separate distinct classes. The checker executes those words and checks the observations and transitions of every native state.

| Source kind | Native input | Meaning of the old marks |
| --- | --- | --- |
| [Words](examples/words.json) | An alphabet of distinct characters, maximum length, and removal rule `head` or `first-matching` | Each character's count and a distinct failure observation |
| [Forests](examples/forest.json) | Number of named vertices, `distinct` or `idempotent` edge insertion, and whether to `preserve_degrees` | Acyclicity and optionally the vertex degree vector. A distinct second edge between the same endpoints creates a two-cycle. |
| Table | Ordered lists of string `states`, `actions`, one string per state in `observations`, and one row of target state names in `transitions` per state with one column per action | The supplied observation names |

For a forest, use the same build and check commands with `examples/forest.json` and a fresh output path. The [insertion query](examples/insert.json) joins two components, then closes a cycle. With distinct edge insertion, the exact class records the partition of the named vertices into connected components and any supplied degree readings. It need not identify which original edges form the closed cycle. Click through two trees with the same partition to see where native path identity and the prediction supplied by the marks differ.

**Scope.** The supplied old observation must express the target, the native action semantics are given, and the executable enumerates the finite model. For N states, A actions and K final classes, it materializes NA transitions and up to K(K−1)/2 separating words. Enumeration can dominate a direct native proof. For forests with a fixed boundary, path connectivity also suffices in the presence of arbitrarily many hidden interior vertices when additions use fresh interior vertices between named boundary endpoints and only acyclicity is observed. The mathematical proof uses the native forest structure; the finite builder takes an explicitly bounded number of vertices.

The same finite equivalence is available as [reusable bookmark identity](../selection_identities/README.md). Encode each action as a unary operation and add the old observation as an operation into an observable sort. The public examples here provide native adapters and an executable explanation of what all specimens sharing the old marks could have done. The choice of preimage assertions and the native interpretation of a class as a connectivity or word drawing remain part of the method's design. [Proofs, original graphical explorer and review](../../../archive/docs/research/addressed/Q164.md)
