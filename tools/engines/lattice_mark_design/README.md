# Derive marks and contacts for two lattice operations

Give the native labels and the tables for meet and join. Choose which of those operations the reader must perform independently at each completed mark, and how many positive facts one contact may test simultaneously for the other operation. The compiler derives the meanings of the marks, groups them into a minimum number of graduated rails, and derives sound implications for combining operands. An incomplete partial firing state records currently established facts. The reader may reuse the resulting operand after reaching closure.

From the repository root run

```sh
python3 tools/dm.py run lattice_mark_design examples/rank-3.json /tmp/contact-design.json --html /tmp/contact-design.html
python3 tools/dm.py check lattice_mark_design examples/rank-3.json /tmp/contact-design.json
```

The four primitive features have bit weights 1, 2, 4 and 8. Each subset of fewer than three features is a possible state. Three or more features close to the whole state, labeled 15. Meet intersects native states; join closes their union. The two complete tables appear in the source. The compiler receives opaque labels and uses only the native tables to find four mandatory tests. From 3 (features 1 and 2) and 4 a reader must obtain 15. The interaction requires three inputs on the mandatory marks alone. If every contact accepts only two, two additional maintained native predicates suffice, and exhaustive search excludes every smaller augmentation. The HTML traces the raises that expose all four features. Replace the source with `examples/rank-2.json` to require closure from any two features: the same four feature tests need no helpers.

Table entries and the operands in `operations` are zero-based indices into `labels`. The `retained` operation defaults to meet. Selecting join reverses the order used to find the marks. A public order can break ties. Read `available_encoding.state_codes` for each native state's complete interpretation; `rules` give the simultaneous premises and conclusions, and `rails` index nested tests. The checker independently executes the emitted rules for every pair of native states and checks the native results. The report includes an antichain bound for the rails, an arity obstruction, helper search and the conditions for an alternative generator code.

The method assumes a finite lattice, binary threshold latches or ordered minimum rails, positive rule firing and faithful readback of every native state. The least helper count concerns additional native thresholds in this architecture. Checking the input and enumerating rules have separate costs; the helper search can be exponential. Storage in an operator's head or permission to abandon independent updating changes the design problem. [Proof, transfer tests and independent review](../../../archive/docs/research/addressed/Q162.md#round-02--deriving-a-design-from-native-operations)
