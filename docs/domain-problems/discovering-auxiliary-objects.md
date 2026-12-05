# Discover which related objects are worth drawing

Six states come with a yes/no table. For two distinct states, the learner wants to point to a shared part that explains a yes. The source names no parts. The designer supplies a *reading rule*: a pair is related precisely when its two rows carry a common mark. That rule still leaves the tool to determine how many marks to introduce, which states carry each, and whether a different reader would do better.

Generate the six-state example from the repository root, using a fresh output directory. Open `diagram.html`, select the auxiliary-evidence requirement, and compare its tied solutions. Then switch to the comparison by stored fields.

```sh
python3 tools/dm.py design tools/examples/briefs/auxiliary-witnesses.json --out /tmp/shared-parts
```

## Two different explanations for exactly the same source

To interpret this example, think of the six states as the pairs AB, AC, AD, BC, BD, CD. Two different pairs are related when they intersect. The solver receives the shuffled adjacency table with opaque state names. The letters here let us describe the two optimal solutions.

| Given the states AB and AC | Which derived part explains their adjacency? | What else belongs to that part? |
| --- | --- | --- |
| Use four marks for stars, one per letter | The star at A | AD is its third member |
| Use four marks for triangles, one per triple of letters | The triangle on ABC | BC is its third member |

![Two incidence displays for the same six pairs. AB and AC carry star A on the left and triangle ABC on the right.](../../guide/figures/shared-part-choices.svg)

Every mark’s supporting states must be mutually adjacent. Here a mark covers at most three of the twelve related unordered pairs, so at least four marks are needed. Both designs attain four, and they are the only minimum support families up to renaming the marks **with the source states held fixed**. The star at A contains AD and the triangle on ABC contains BC. Changing a mark’s name cannot change which source row contains it. Taking each pair to its complementary pair exchanges the two families and preserves the table. The mathematics therefore permits returning both without privileging either one. If the designer requires a single incidence diagram invariant under every source symmetry, the smallest has eight marks. Requiring one invariant diagram with a *unique* witness for every related pair instead takes twelve.

A different table can force the parts. Use pairs from five letters, again forgetting their names. The resulting ten states have thirty adjacent pairs. Each mark covers at most six, and every group of four mutually adjacent states is a star. Five marks are sufficient, so every minimum solution has exactly the five star supports. A recovered star is forced by the table *and this reading rule*. That fact alone does not identify a physical component, a causal dependency, or a record someone previously selected.

## Decide whether to introduce a part at all

On the six-state example, asking only for yes/no answers favors a quotient with three classes. Each class consists of two complementary pairs, and adjacency holds precisely between different classes. This costs nine static fields under the supplied tariff. Each four-mark explanation uses sixteen: four headers and twelve incidences. Requiring a shared witness changes the winning designs. A quotient that reports the correct truth value need not tell the learner which common part to inspect.

On the ten-state example, five marks plus twenty incidences cost twenty-five such fields. The direct table stores forty-five answers. Under a cap of one addressable field inspection, the direct table can answer a query that the common-mark reader must search two rows to establish. Changing the cost of a mark reference to its bit width can also change the ranking. The report compares a specified collection of direct, quotient, tuple-record and auxiliary readers, charging static description fields and reader operations separately. It does not measure a learner’s attention. [Compare actual depictions](diagram-quality.md)

A relation can also have several distinct roles. A mark then admits a set of values for each role and certifies every tuple in their Cartesian product. Consider the ternary relation consisting of 000, 011, 101 and 110. Allowing both bit values at any one role would certify a false tuple, since changing just one bit changes parity. Four singleton products are therefore necessary, at a cost of four headers and twelve references. The direct truth table takes eight fields. The procedure can establish when a proposed sort of part offers no reuse.

## Discover resources for commands

The same design question arises when the source gives only a partial command table. Which auxiliary quantities would let the learner see why a step can proceed or why it is blocked?

```sh
python3 tools/dm.py run auxiliary_objects examples/resources.json --out /tmp/command-resources
python3 tools/dm.py check auxiliary_objects examples/resources.json /tmp/command-resources
```

The procedure considers Boolean observations on the source states together with local partial updates for each command. A retained candidate must reproduce every legal transition. Collectively the coordinates must block every illegal step, and distinguish states if the task asks to recover an exact endpoint. Three independent one-shot commands can be explained by three availability bits. Complementing a coordinate and exchanging its local set and clear operations gives an equally valid representation. A blocked command identifies a failed coordinate and leaves the state unchanged. The checker compares transitions from every admitted source state, so induction covers command words of arbitrary finite length.

With independent commands, running A then B or B then A can lead to exactly the same final state. A derived resource can explain how either run was legal. To answer “which command did I perform first?” the interface needs a retained history or a theorem showing the answer is constant over all runs to that endpoint. An endpoint decoder, however accurate, supplies neither. The executable accepts finite relation tables and finite partial command systems within its specified reader and update vocabularies. An obstruction to a Boolean-coordinate design can coexist with a direct table that answers every requested judgment. [Worked linked-witness views](instance-views.md) · [Executable inputs and guarantees](../../tools/engines/auxiliary_objects/README.md)

## When an explanatory mark can become a selection

Give the mark a native membership reading. A maximal clique can split into two maximal triangles after one edge deletion. Both may qualify as continuations; keeping one automatically would assert a choice the original selection never made. A retained participant can distinguish the alternatives if following that participant is one of the reader’s purposes. Before offering an edit, specify its native effect and which outside readings it must preserve. Removing the highlight, erasing its internal edges and deleting its vertices are different acts. The finite support construction derives the lawful continuations and bounded native scripts under those declarations. [Interactive graph and equation reader with instructions](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q178/README.md) · [Scope and checks](../../archive/docs/research/addressed/Q178.md)
