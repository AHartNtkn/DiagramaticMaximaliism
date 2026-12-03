# Carry a graphical reading between finite lattice models

Given a finite lattice by its order, derive a set of binary marks for drawing its elements. A mark tests whether an element lies above a particular join-irreducible. Every element gets a distinct selection. The device requires meet to be readable by intersection and permits one simultaneous round of AND rules. The compiler derives the marks, a smallest complete list of rules for that device, and the precise condition under which plain union computes join on legal selections. With a map between two lattices, it also derives which source marks suffice to read each target mark.

## Try a quotient that hides a failed rule

The source has elements $0<a<b<1$ and $0<c<1$, with $c$ incomparable to $a$ and $b$. The map merges $a$ and $b$ into one element of a four-element Boolean lattice. Its target admits the stronger union reading. Run the example with Python 3 from the repository root. [Input](examples/quotient.json) · [Map drawing](examples/quotient.svg)

```sh
python3 tools/dm.py run lattice_languages examples/quotient.json /tmp/language.json --svg /tmp/language.svg
python3 tools/dm.py check lattice_languages examples/quotient.json /tmp/language.json
```

The source marks have thresholds $a,b,c$. Its two gates add $a$ when $b$ is present and add $b$ when both $a$ and $c$ are present. Thus $a\vee c=1$. The example reads $b\wedge(a\vee c)$, whose source value $b$ selects $a$ and $b$ (mask 3). In the target, this value selects just the first mark (mask 1). Replacing the term by $(b\wedge a)\vee(b\wedge c)$ gives source value $a$ and the very same target reading. An equation observed in the quotient can therefore fail in the model you started with.

## Give the compiler a model or map

- For a single model use a JSON object with a nonempty square Boolean matrix `leq`. Entry $i,j$ says that element $i$ is below or equal to element $j$. Optional `name` and `labels` affect presentation. The compiler checks the order laws, existence of bounds and both binary operations.
- For transport use `domain` and `codomain` model records plus a `function` array giving one target index per source element. The function must preserve bottom, top, meet and join. The algorithm derives a bundle of target marks for each source mark. Form the union of those bundles and close it under the target rules. This carries the depicted value through any composite of admitted maps.
- In either input add an optional `read` with a `valuation` mapping variable names to source element indices and a `term` over the forms `["var","x"]`, `["zero"]`, `["one"]`, `["meet",s,t]` and `["join",s,t]`. For a map, the SVG and report include the reading before and after transport. Provide absolute paths for custom inputs when using the toolkit.
- The result includes the computed lattice operations, the element index of each mark threshold in `basis`, one selection mask per element in `codes`, and all implications in `rules`. Bit $i$ represents membership of mark $i$. An arrow's `tests` list identifies all inclusion-minimal tests for each target bit and the tests using the fewest source marks. Several choices can tie even when they are exchanged by a symmetry. The checker independently reconstructs the operations from the original input, checks the generated rules, and evaluates any requested reading.

## What the device assumptions buy

Join always works by union followed by closure. Distributivity is necessary and sufficient for union alone to work on every pair of *legal* selections. Arbitrary raw masks in a distributive lattice can still require downward closure. A target mark in a distributive target always pulls back to one source mark, even from a nondistributive model.

The minimum mark count assumes injective depictions, faithful bounds and meet as intersection. Minimal gates assume a fixed minimum vocabulary, positive premises, one head per gate and a single parallel round computing closure on **all** raw masks. Multi-round methods can use other rules. The SVG displays the derived legend and sample selections; optimal inspection time for human readers is a separate question. Dense order tables and subset enumeration can be expensive. Nondistributive models may require exponentially many rules or irredundant tests. The distributive branch checks the whole unary basis without enumerating all subsets. [Proof, evaluation and limits](../../../archive/docs/research/addressed/Q130.md)
