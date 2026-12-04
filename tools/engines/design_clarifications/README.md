# Which clarification changes the design?

A person wants one yes/no reading of a selected state. They will name the intended program when reading the display, after the original state is out of reach. Which two native states should a designer show them now? Ask whether the wanted reading must distinguish the pair. Stop as soon as one encoding within the storage budget will work for every surviving answer. The person can still be undecided about which of several programs they want.

## Try a dial

Six named dial positions form a cycle. Turning advances one position. Ringing is possible at north. The brief permits any number of turns followed by a ring, and asks whether that program can complete. From these rules the tool discovers six distinct readings. Run from the repository root with a fresh output directory.

```sh
python3 tools/dm.py run design_clarifications examples/dial.json --bits 1 --out /tmp/dial-choices
python3 tools/dm.py check design_clarifications examples/dial.json --bits 1 /tmp/dial-choices
```

Open `/tmp/dial-choices/dialogue.html`. The first question asks whether north and amber must be distinguished. Ringing immediately distinguishes them. Turning once and ringing fails from both. Expand either reply to see the next question or a table of retained messages. Select a native state in that table, store its message, then read whether a surviving named program completes. The maximum number of questions with one retained bit is three. With two bits it is two; with three bits the full dial position fits at the outset. [Dial input](examples/dial.json)

To change the law, let `ring` also succeed at south by setting its entry to `"south": "south"`. Opposite dial positions now have identical readings. Three distinct programs remain up to their effects on success, and a two-bit display needs no clarification. To change the conversation alone, keep the original source and add `"comparisons": [["north","amber"]]` at the top level. For two retained bits, one reply leaves four singleton readings and five necessary messages. The displayed obstruction names the programs giving the same reply and the minimum message count for that class. Three retained bits can serve every branch.

## Supply another subject

Give distinct string names in `states`, a list of selectable names in `selected`, and one full state table per action in `actions`. Each entry is a successor name or `null` for an unavailable action. The deterministic `grammar` gives a positive state count, an initial state, accepting states and one transition array per native action. Number grammar states from zero. Set `brief` to `nonconstant_success`. Omitting `comparisons` allows every pair of selected states; an explicit list restricts the available questions. The [stack example](examples/stacks.json) uses two partial pop commands. The same compiler derives a different set of candidate questions on these states.

The reader contract supplies the language of possible tasks, pair comparisons, stable correct replies and an arbitrary fixed-width per-state message. The procedure derives which programs give distinct nonconstant readings on selected states, candidate comparisons, all answer branches and an encoder with its named decoders. A missing nonconstant reading means the partial brief itself is inconsistent. Geometry of the marks, public table size, setup time and human preferences require separate assumptions.

The output `policy.json` includes representative programs for the closure of completion domains. The checker replays them in the original tables and checks seeds and predecessor closure in the grammar. It verifies the specified storage budget, the optimal worst-case question depth, every permitted reply on the policy, and each remaining named program on each selected state. It shares the minimax solver with the producer. The engine tests also compare with a forward transformation search on changed native sources and a separately computed decision-tree optimum.

Exact search can be exponential in the number of states and surviving uses. Symbolic results for prefix stacks, consumable inventories, binary linear forms and ordered thresholds are given with their own resource assumptions. [Proofs and review](../../../archive/docs/research/addressed/Q152.md)
