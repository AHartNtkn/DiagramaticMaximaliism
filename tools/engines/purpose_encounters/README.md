# Find activities in the gap between a construction and its effect

A native construction has two kinds of information: which function it computes and which calls actually built it. If fewer calls can yield the same function, show the savings. If two constructions compute the same function but disagree at a node of their original trees, show the cheapest such inspection. Given a bound on what can be retained, determine whether one figure can answer all the resulting questions. [Mathematical scope and independent checks](../../../archive/docs/research/addressed/Q167-round-02.md)

From the repository root run

```sh
python3 tools/dm.py run purpose_encounters examples/moves.json /tmp/move-purposes.json --calls 3 --bits 3 --html /tmp/move-purposes.html
python3 tools/dm.py check purpose_encounters examples/moves.json /tmp/move-purposes.json
python3 tools/dm.py run purpose_encounters examples/join.json /tmp/join-purposes.json --calls 3 --bits 3 --html /tmp/join-purposes.html
python3 tools/dm.py check purpose_encounters examples/join.json /tmp/join-purposes.json
```

Open the first figure. Compare two constructions that agree on all five starting positions. One native reading asks for a minimum-call way to get the same effect. Another asks which command the original record ended with. There are five effects, three last-node answers (including the unchanged input) and eleven attained pairs. Eight messages suffice for either offer alone. Choose the guarantee before selecting a fresh construction to capture. Its message then lets you execute a shortest recipe on a new input or read the original last node, according to that choice. At four bits you can instead retain the original record. For binary union on four sets, five joint answers fit into three bits. The same workbench builds a joint figure immediately.

Give the source's `elements` as distinct native value names. For each total operation supply its distinct `name`, its integer `arity` and the `table` of output indices in lexicographic argument order; a constant needs a one-entry table. The method executes free call trees with one port per position up to the largest operation arity, with at least one port. Each occurrence costs one call, including repeated occurrences of the same argument tree. It enumerates the admitted trees, evaluates their complete native functions, locates all cheapest original-node inspections whose answers cannot be recovered from those functions, and counts the distinct joint answers for every bundle of offers. The checker independently reconstructs native trees, functions, witnesses and message counts.

The call limit bounds total occurrences, so short records can still generate expensive searches on a wide signature. A fixed-width retained register is the per-record resource; public decoder tables and capture work are separately reported. The procedure assumes the original syntax is available at capture. A shorthand that expands before execution contributes neither an independently recorded call nor a new cheap action. The source supplies its native operations. The compiler adds a tree-record interface and an interest in saving work and preserving otherwise lost evidence. A person may decline both.
