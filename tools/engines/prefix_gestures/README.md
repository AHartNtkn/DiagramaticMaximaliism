# Draw a state as movable prefixes

Use this when the states form a finite distributive lattice and a permitted atomic edit moves between adjacent states in its order. The input gives the order and can restrict either direction of any such move. The device shows stacks of cells. Dragging a boundary by one tick changes exactly the mathematical fact written on the crossed cell.

In the five-state [example](examples/branches.json), reaching either branch requires passing through state `a`. With the requested workload `0 → a → ac → abc`, the compiler puts the cells labelled `a` and `ac` on one stack. Filling both in one stroke implements the first two changes. A stroke on the other stack can then reach `abc`. Labels are state identifiers. A filled cell labelled `ac` means “the current state is at least `ac` in the source order.”

From this directory, using Python 3.10 or later:

```sh
python3 lattice_synth.py --input examples/branches.json --output /tmp/prefix.json --svg /tmp/prefix.svg --gestures '[[0,3],[1,1]]'
python3 check.py --input examples/branches.json --output /tmp/prefix.json
python3 -m unittest test_prefix.py
```

Open `/tmp/prefix.svg` to see the final state. The JSON lists the meaning of every cell, the available ticks at each state, and the trace through the original state identifiers. Here the first stroke requests three ticks, crosses two, and stops at the stack end. The second crosses one. Omit `--gestures` to draw the initial state. Each stroke is a zero-based chain index and a signed number of ticks. Motion stops before the first unavailable tick, even when the target beyond it would be legal.

**Input.** Supply distinct string identifiers in `states`, the `initial` identifier, and the full reflexive and transitive order as `leq` pairs. The order is checked. The optional `allowed` list restricts directed cover moves. Omitting it enables both directions of every cover, including covers whose application would violate a domain-specific invariant you have not specified. The optional `traces` are monotone paths through allowed ticks. Repeating a path increases its weight. A positive integer `frontier_price` sets the cost of each stack (default 1).

**Construction.** States with exactly one lower cover supply the cell labels. The occupied labels of a state are precisely those below it. Every state can be recovered from its occupied labels. Stacks partition the labels into chains. All comparable pairs are considered for adjacency on a stack. A link saves one boundary and can save stroke starts when successive workload ticks cross its two labels. Maximum-weight matching minimizes boundary price times stack count plus the number of stroke starts. The JSON gives one optimal layout. The checker validates the layout, each permitted action, replayed intermediate states and the matching bound directly against the input.

**Scope.** The designer or source adapter chooses the atomic change policy, any workload and which distinctions to preserve. The compiler derives the cells, which cell implements a given change, and an optimal grouping for this prefix device. Different chain partitions can realize exactly the same semantic changes. A command that groups ticks along the same chain can match the stroke count. The objective prices neither physical target acquisition nor display resolution. The SVG is a static drawing of the selected state. [Affine edits under supplied observations](../../../docs/domain-problems/affine-observation-edits.md)
