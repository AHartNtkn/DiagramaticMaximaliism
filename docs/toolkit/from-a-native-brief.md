# Find out what a drawing must let someone recover

A user may ask for the actual construction of an object, one possible construction, or all its constructions. These purposes can agree on the same simple cases and demand different marks elsewhere. Begin with a question in the user's own mathematics. Write what would count as a complete answer, when the reader will choose the question, what the maker can observe beforehand, and what evidence has to remain the same across later readings. Record a missing premise as a choice with native consequences.

**Try a native calculation against a physical reading.** Suppose the subject consists of affine maps of the rationals, $x\mapsto ax+b$, with positive rational multiplier. The user wants all maps commuting with a chosen map. Expanding the two compositions shows that the candidate $(c,d)$ commutes with $(a,b)$ exactly when $(a-1)d=b(c-1)$. The determinant in this equation suggests putting coefficient pairs in a plane centered on the identity $(1,0)$. A nonidentity input selects the rational points on a line in the positive-multiplier half-plane. For the identity the equation admits the entire half-plane. Print the equation and its domain beside the marks so the reader can decide exact rational membership beyond screen precision. [Worked coefficient atlas](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q199/Q199-centralizer-transport.png)

If a single conjugating map $U(x)=sx+t$ must carry all those solutions across a change of coordinates, transform *each* candidate by $(c,d)\mapsto(c,sd+(1-c)t)$. With the identity as the chosen map, every $U$ fixes it. A reader selecting $U(x)=2x+3$ sends $3x+2$ to $3x-2$. Choosing $U(x)=x$ leaves $3x+2$ in place. Either transports the entire centralizer onto itself, yet their answers for the selected member differ. The figure needs the chosen witness for this purpose. [Derivation, alternative uses and tested readers](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q199/Q199-resolution.md)

## Build a diagram when the available inspections are known

Suppose four named marks encode an unknown total order and the reader can inspect which of a chosen pair comes first. What inspection should they make next to decide whether the order is an even or odd permutation of ABCD? The generator takes a finite list of cases, the result and cost of each permitted inspection, and the set of acceptable native answers in each case. It constructs a branching diagram. A leaf is justified as soon as all remaining cases have a common answer. At other positions it chooses the inspection minimizing the largest remaining cost. With finite deterministic observations of positive cost, repeating a known observation is unnecessary. This gives an exact optimum by recursion over smaller sets of remaining cases.

```sh
python3 tools/finite_readback/design.py tools/finite_readback/order.json Parity /tmp/order-parity.html
python3 tools/finite_readback/design.py tools/finite_readback/order.json 'A or B first' /tmp/first-name.html
```

The first diagram needs at most five comparisons, and some case requires all five. For a lower bound, a leaf's comparisons define a partial order. If it has several total extensions there is an extension with consecutive incomparable elements that can be exchanged, reversing parity. Thus every correct leaf determines the entire order; a binary tree needs at least 24 leaves. By contrast the second purpose needs just one comparison. Remove the A–B inspection from the allowed observations and orders ABCD and BACD become indistinguishable but have opposite parity. The generator reports the contradictory cases. The result concerns readback under the chosen access. Drawing an ahead-of-time parity bit could make reading cheap if the designer is also granted and pays for the native observations that determine it. [Example input](../../tools/finite_readback/order.json) · [Diagram generator](../../tools/finite_readback/design.py)

For a new subject, checking a candidate inspection vocabulary is one available operation. A general proof calculus can also enumerate every proposal and proof expressible for a faithfully specified source, device, reader and native purpose. A certified design will eventually be encountered by fair search. Its search cost can exceed the useful lifetime of the brief. To make a constructive handoff under a real budget, identify who can determine the operational meaning, why the proposed observation is affordable, and which simplification or additional native evidence would put a useful figure within reach. [Construction calculus and scope](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q199/Q199-resolution.md)

## Turn a native proof into a working figure

Start with what the reader has actually observed. If they promise an answer about the actual object, it must be correct in every native situation still compatible with those observations. If they may choose a witness and later answer questions about it, keep that choice throughout the later answers. A proof may mention hidden quantities. To turn the proof into a procedure, each executed test, witness choice and update must use information available to the actor at that time. Account for the cost of obtaining it. [Native obligations and extraction](../../archive/docs/research/responses/incorporated/bundle-932f605/Q199/continuation/general/native-obligations-and-extraction.md)

Here is a brief where that distinction determines both when the reader may answer and what the picture needs to retain. A recorder receives a finite sequence of high and low signals. At the end someone asks whether the number of adjacent high–high pairs is odd. Pairs may overlap. The sequence length is unknown until the end marker arrives, and no earlier signal can be reread.

When the next bit arrives, the only possible new pair ends at that bit. Keep the previous bit, initially zero, and the parity of the count, also initially zero. Flip the parity exactly when both the previous and the new bit are high. Then remember the new bit. Induction over the input gives the exact answer at the end for every finite length. The following table gives a direct depiction with four positions.

| Previous bit, parity | On low, move to | On high, move to |
| --- | --- | --- |
| low, even | low, even | high, even |
| high, even | low, even | high, odd |
| low, odd | low, odd | high, odd |
| high, odd | low, odd | high, even |

All four positions have a reason to exist. The empty prefix, 1, 11 and 110 reach the four distinct states. Two prefixes of opposite parity can already be distinguished by ending the sequence. For prefixes of the same parity with different previous bits, one further high followed by the end distinguishes them. This proves a four-state minimum for a deterministic one-pass reader with no external memory.

One can build a figure without first deriving a bespoke drawing convention. Express the two-bit proof as a [scalar procedure](examples/adjacent-pairs/procedure.json). A fixed compiler lays out tape cells, instruction rows and routes the reader follows between them. The `more` port supplies one bit announcing whether there is another signal. The `signal` port supplies that signal only when it is due. This encoding and the ability to read and update literal marks are part of the handoff. These commands build and replay the figure from the repository root.

```sh
compiler=archive/docs/research/responses/incorporated/bundle-932f605/Q199/continuation/general/native_bit_compiler.py
python3 "$compiler" compile docs/toolkit/examples/adjacent-pairs/procedure.json /tmp/pair-controller.json
python3 "$compiler" render /tmp/pair-controller.json /tmp/pair-worksheet.svg
python3 "$compiler" run /tmp/pair-controller.json docs/toolkit/examples/adjacent-pairs/session.json
```

[Open the generated worksheet](examples/adjacent-pairs/worksheet.svg). The disk marks the current instruction. The diamond marks the tape position being read or written. Branch at a test using the received or retained bit and follow the printed route to the successor row. The [example signal](examples/adjacent-pairs/session.json) is 111. Its pairs at positions 1–2 and 2–3 yield the output `odd: 0`. Without the end marker the procedure blocks because extensions can still change the answer. If the subject instead counts **disjoint** high–high pairs, consume each completed pair by clearing the previous bit when the parity flips. On the same signal the output is now one.

The compiled figure has 13 instruction states and two tape bits. For the completed example, replay of the printed routes took 22 scalar instructions and 287,191 modeled glyph actions, including the prescribed marker scans. The small table affords one position update per received signal if a reader can locate its row and column. Those lookups need their own justification and cost. Both designs return the correct native answer. The compiler gives a uniform finite graphical realization once a bounded-space causal implementation and its proof exist. It leaves work for the designer when the task calls for a more revealing or affordable geometry, or when actual readers must learn a convention.
