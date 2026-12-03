# What can one bit explain about two swaps?

Three distinct symbols fill three slots. `left` exchanges the first two slots, and `right` exchanges the last two. A third command, `inspect`, succeeds on even permutations, leaves them unchanged and blocks on odd permutations. The input names six states and gives three transition columns. It supplies neither slot contents nor parity labels. The task asks where a sequence first blocks. [Input table](rotating-register.json)

```sh
python3 tools/dm.py run auxiliary_objects examples/rotating-register.json --out "$PWD/rotating-view"
python3 tools/dm.py check auxiliary_objects examples/rotating-register.json "$PWD/rotating-view"
```

Open `rotating-view/diagram.html`. Start at `H` and issue `left`, `right`, `inspect`, `left`, `inspect`. The source visits `V`, `M`, `M`, `C`, then blocks at `C`. The winning one-bit display can predict each success and locate the final failed guard without distinguishing `C` from the other odd permutations. Executing `left` twice and doing nothing have the same exact endpoint, so even an exact endpoint would leave the command history ambiguous.

| Task and allowed local effects | Cheapest stored design | If an auxiliary record is required |
| --- | --- | --- |
| Locate the first blocked command, all partial Boolean maps | One bit, two tied descriptions, 10 fields each | Same two descriptions |
| Also identify the exact source endpoint, all partial Boolean maps | Dense transition table, 18 fields | One record per defined transition, 60 fields |
| Locate the first blocked command, only identity, put and take | Two-class transition table, 14 fields | One record per defined transition, 60 fields |

For the second row, set `identify_state` to `true` in a copy of the input. For the third, keep `identify_state` false and set `alphabet` to `pure`. The costs count static data fields in the declared reader library. A bit design also maintains one live bit. Competing readers retain a source or class identifier. Initialization, field inspections and writes incur separate runtime costs.

**Why the one-bit choice wins.** Both swaps invert parity. The guard for `inspect` reads parity and leaves it unchanged. One stored description marks `M`, `H`, `D`; its complement marks `R`, `C`, `V`. Each uses one coordinate header, three state memberships, and a command identifier and effect tag for each of three commands. Every state from one triple must be distinguishable from every state in the other, since `inspect` immediately separates them. The two descriptions have different incidences over the same source. An automorphism preserving command names must preserve the enabled set of `inspect`, so it cannot exchange the two triples. The choice here is which truth value gets the mark.

**Why more bits cannot recover the endpoint under this rule.** Each coordinate has its own unary update for each command. Following `left` with `right` cycles the three even permutations and also cycles the three odd permutations. On each cycle the composite Boolean update returns every represented bit to its starting value after three iterations. A Boolean value has period at most two, so any such value has period one. Every coordinate is consequently constant on each triple. Each of the six pairs within a triple remains inseparable even with arbitrarily many such coordinates. Each swap separately is an involution. The obstruction comes from their composition. The dense table still returns exact endpoints. Restricting the alphabet to identity, put and take also prevents toggling a nonconstant bit on a command enabled at every state, which rules out the one-bit legality display.
