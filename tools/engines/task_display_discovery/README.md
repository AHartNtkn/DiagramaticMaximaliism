# Discover a display under a resource bound

Which distinctions must a display keep? Which cells should a reader inspect or rewrite? Give the designer’s subject, task and resource model. Each supported family constructs a display and checks it against the original input. When a requested budget is impossible, the certificate states the class of designs it excludes.

From the repository root, give the command a new output directory.

```sh
python3 tools/dm.py design tools/examples/briefs/display-memory.json --out /tmp/task-display
```

Open `/tmp/task-display/diagram.html`. Select the source `10` and run the two prefix queries. The first bit and the parity of both bits each have their own one-cell reading. Run `flip1` and inspect the writes. Changing one source bit can change both stored answers. This is a concrete trade-off between reading and editing the same four source states. Try [the stricter budget](examples/finite-impossible.json). No two-cell interpretation supports the specified commands with both one-read queries and one-write updates. The viewer lets you follow an instruction choice in a checked refutation. [Design brief](../../examples/briefs/display-memory.json)

## Choose a task

| Subject | Source and task fields in a `dm.design/1` brief | What to inspect |
| --- | --- | --- |
| Finite source with tabulated commands | `subject.kind = finite_query_system` with `states`, `queries`, `updates` and `task.kind = design_bit_memory` with `budget`. Query tables give one answer per state, and updates give zero-based successor indices. Budget fields are `bits`, `query_reads`, `update_reads`, and `update_writes`. | See the decoder, the path taken by an adaptive routine and its cell accesses. A checked exhaustive obstruction ranges over every faithful partial decoder in this model. [Finite memory](examples/finite.json) · [Four-point matchings](examples/four-point-matchings.json) |
| Prefix queries and bit flips | `bit_sequence` with `n` and `presentation` (`raw-bits` or `cumulative-parities`) and `design_prefix_parity` with `budgets`, `admissible_designs: "interval-xor"` and `routing: "explicit-unshared-routes"`. See the example for budget names. | Flip a source bit and select a prefix. The highlighted interval cells are the ones written or inspected. The certificate reports loading, routing and persistent storage separately. Exhaustive cost conclusions concern the declared interval summaries and route representation. [Prefix parity](examples/parity.json) |
| Words consumed one letter at a time | `append_only_words` with `alphabet` and `forbidden` and `design_monitor` optionally takes `state_budget`. The alphabet consists of distinct single-character symbols. | Append letters, follow the current state, and compare two histories using a suffix that distinguishes their answers. The state lower bound applies to deterministic append-only monitoring. [Word monitor](examples/automaton.json) |
| Poset of parts, or a finite distributive lattice | `finite_poset` with `labels` and `edges` (pairs of indices in increasing order of the poset), or `finite_lattice` with `labels`, `join` and `meet` tables of indices. Use `design_chain_coordinates` as the task. | The cut on each ordered chain encodes an ideal. Selecting a part adds its required predecessors. Deselecting it removes its successors. In the table case the viewer identifies the corresponding original lattice element. A matching antichain proves the dimension bound for coordinatewise chain embeddings. [Poset](examples/lattice-poset.json) · [Tables](examples/lattice-tables.json) |

The same design command accepts each native example directly. To generate a native certificate or check it separately, run

```sh
python3 tools/dm.py run task_display_discovery examples/finite.json --out /tmp/native-display
python3 tools/dm.py check task_display_discovery examples/finite.json /tmp/native-display/certificate.json
```

The registered run/check commands use paths relative to this engine directory. Use absolute paths for your own files. `source.json` records the exact specialist input, `certificate.json` contains the routines, coordinates or obstruction, and `verification.json` records the result of rerunning the mathematical checker. For large parity inputs, adding `--first` to the native run accepts a feasible tree without asserting global optimality. An interrupted search leaves feasibility undecided. Finite-cell exhaustive search can become expensive even on small inputs.

## Compare equivalent source presentations

Give two finite query/update tables, a state bijection, a binary source word for each state, and one shared post-loading cell budget. Query and edit names must agree across the tables. The comparison verifies all answers and successors under the bijection, builds a separate certificate for each table, and reports the resources of the original encodings. Run from the repository root.

```sh
python3 tools/engines/task_display_discovery/compare_presentations.py tools/engines/task_display_discovery/examples/presentations.json --out /tmp/display-pair
```

In `comparison.json`, `direct_query_reads` gives exact worst-case adaptive bit inspections on a valid original word, with free fixed code and local computation. A constant answer needs no probes. Otherwise the program tries each bit that splits the remaining states and minimizes one plus the larger remaining depth. The same calculation finds the reads needed to emit the other encoding or to load the selected design. Output width is reported separately. `peak_source_bits_changed` measures the largest Hamming distance for a named edit if the source is kept current. Locating those bits and maintaining a separate display can add work.
