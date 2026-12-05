# Draw a demonstration or the reason for a judgment

## Which proof did the author give?

Suppose a native record binds the result of each typed rule invocation and returns an ordered list of references. The subject allows bound names to change, independent bindings to exchange order, and unused invocations to disappear. Some rules may additionally allow two invocations with exactly the same ordered premises to count as one. The input supplies proof equations. Which rules permit that merger is a design output.

For each rule, compare calling it once and returning its output twice with calling it twice on the same premises and returning both outputs. Try routing generic inputs into the supplied equations and projecting pairs of outputs that expose this distinction. Then check every full equation under exactly the merger laws recovered. Passing both steps proves that the two equational descriptions generate the same proof equivalence at every boundary. Failure of this finite test can leave a presentation undecided by the method.

On success, draw one node per live invocation, with ordered references to its premises. Identify duplicate nodes only when the rule's equation warrants it. Use ordered output anchors. The native proof can be recovered by listing the nodes in any dependency order. To compose two figures, plug outputs into inputs, discard nodes no longer needed by any result, and merge exactly the duplicates now justified by the native policy. An identity preserves invocation distinctions. Discarding an output can erase them.

Try the [binary-rule input](../../tools/proof_records/example.json). It promises that equal invocations of `make` can merge. The first proof copies one input. The second returns `make(a,b)`, `make(b,a)` and `make(a,b)`. Before substitution there are two distinct ordered premise lists. After substitution the three results refer to one node. From the repository root, generate the figure with Python and Graphviz:

```bash
python3 tools/proof_records/draw.py tools/proof_records/example.json > /tmp/proof.dot
dot -Tsvg /tmp/proof.dot -o /tmp/proof.svg
```

The [rendered result](../../tools/proof_records/example.svg) has two numbered premise edges and three result anchors. Replace the input's `equations` with an empty list and rerun. The three invocations remain distinct even though their values have the same type and their premises match. The layout and wire shapes are discretionary. Incidence, port order, live invocation identity and the justified mergers carry the proof semantics. The discovery theorem assumes typed ordered bindings, the stated structural laws, and access to premise selectors. [Construction and proof](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q127/Q127-request-02-resolution.md)

## What does the figure allow the reader to infer?

Given typed maps with a certified factorization of a composite, classify what information the composite preserves and what information it resets. Suppose f maps B to A, g maps A to B, and f after g is the identity on A. Assign one column to each a in A and place each b in its f(b) column. Put the distinguished g(a) at height zero and assign different heights to other states in that column. Applying g after f preserves the column and takes the probe to height zero. It fixes every state exactly when there are no other states. Applying it twice always agrees with applying it once. If A and B are finite and have equal cardinalities, the premise already accounts for every state. The same argument using a count requires a justified finite census.

For example, take A = {0,1,2}, B = {0,1,2,3,4,5,6}, f given in B order by (1,2,0,1,0,0,2), and g in A order by (4,0,6). Start at 2 in the column of 0. The first move reaches 4; a second move stays at 4. Thus the figure exposes an actual failure of identity and a reason for idempotence. The compiler also accepts supported composites of named maps and exact piecewise translations on the natural numbers. In another supported family, permutation order supplies a different argument. A fixed-point-free permutation of three states returns each state after nine applications. Admitting transpositions breaks the claim. Motion around a cycle preserves state distinctions while a drop to the bottom of a column can erase one.

Download the [standalone probe figure](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q182/Q182-02-reader.html) and open it in a browser. Choose the composite case with one extra state. Select the extra point, run the probe once, then twice, and compare its endpoints. In the permutation panel select the changed premise and try nine steps from a state in the two-cycle. The reader sees the native premises, marks and movement. The producer’s verdict is recorded separately.

To compile your own typed unary-map input, use the [complete example schema](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q182/independent-native-only.json) and run the following commands. The reader file gives the coordinates, native labels and derived affine operation for each supported scene. The compiler can also return a native decision without a scene, or say that its certificate search is inconclusive. The seven-case HTML reader displays its bundled scenes.

```bash
engine=archive/docs/research/responses/incorporated/bundle-24f22dd/Q182
python3 "$engine/q182_native_first.py" --compile "$engine/independent-native-only.json" --output /tmp/native-claims.json --reader-data /tmp/native-probes.json
```

The source determines the selected state in each fibre or the native successor structure. Choosing a plane, arranging fibres into columns and using affine interpolation are design resources of this method. The permutation-class search handles at most seven states; the affine permutation scene covers three. [Design argument, alternatives and limits](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q182/Q182-02-resolution.md)
