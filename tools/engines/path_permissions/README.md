# Choose which path operations a drawing licenses

A directed graph records which native steps a reader can take. Additional rules can let the reader replace one path by another or traverse an edge backwards. Give the named interfaces, primitive operations, meaning of path equality and intended reading. The compiler derives the allowed path operations and their native evidence.

From the repository root run

```sh
python3 tools/dm.py run path_permissions examples/counter.json /tmp/path-reading.json --html /tmp/path-reading.html
python3 tools/dm.py check path_permissions examples/counter.json /tmp/path-reading.json
python3 tools/dm.py run path_permissions examples/cleared.json /tmp/path-cleared.json --html /tmp/path-cleared.html
python3 tools/dm.py check path_permissions examples/cleared.json /tmp/path-cleared.json
```

Open the first figure. Advancing a two-bit counter acts by addition of one modulo four. Four steps return each valuation to itself. The figure gives the typed word, the comparison with the empty word, a normalization proof, and the native decoder for reversing either edge. The one-loop model attaches a disk along **four** traversals. Granting a slide after one traversal would identify different native actions. The second source has the same named interfaces and edges but clears the upper bit on each advance. Its directed paths still exist. The displayed counterexample shows why four advances can change the initial valuation, and the inverse test rejects unrestricted return.

## Supply a source and a reading

* `kind: "programs"` takes objects with `name` and register count `bits`. Each named generator has `src`, `dst`, and one Boolean expression per output bit; definitions execute simultaneously. Two parallel words agree if they act identically on every input valuation. Generating the finite category of native actions yields a complete calculus. The number of native functions can be large even on small register banks.
* `kind: "presentation"` takes object names, named typed generators with endpoints, and equations with `src`, `left`, and `right` words. The compiler orients equations by length and then lexicographic order and checks typed critical pairs. A successful check licenses normal-form comparison. An unresolved overlap or exhausted budget leaves the comparison undecided. Native routes can still be recovered. Inverting all edges of an admitted infinite presentation can also remain undecided.
* Set `reading.task` to `witness` with `src`, `dst`, and optional `via` for a shortest directed route or a closed set of reachable positions. This mode works without computing native equality. Use `compare` or `full_homotopy` to obtain the lawful replacements or the decision on ordinary reversal and cancellation. Include `reading.src`, `left`, and `right` to compare two concrete words; the empty word is `[]`. The workbench checks the proof or counterexample for that native input and can show directed equality evidence even when reversal fails.

The geometry has marked native interfaces, directed edges interpreted by actual generators and cell boundaries interpreted by equations. A formal backward traversal in an ordinary path space must decode to a native inverse; this is possible for all paths exactly when the native category is a groupoid. A geometric slide proves the stated equality of histories. It can change path length and work and need not select a fractional native object. Display coordinates and the reading of a physical trace from pixels require a separate interpretation.

[Derivation, audit and scope](../../../archive/docs/research/addressed/Q169-round-02.md) · [Interactive explorer for the native examples](../../../archive/docs/research/responses/incorporated/bundle-1595e0a/Q169/Q169-02-explorer.html)
