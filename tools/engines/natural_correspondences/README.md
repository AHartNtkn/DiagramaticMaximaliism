# Follow a selected item when labels merge

Two constructions can have equally many items at every size. Can someone select an item in either description, recover a partner in the other, and keep that choice through any renaming or identification of labels? Supply the constructor expressions, their collision laws and any required distinctions. The tool either finds natural correspondences in its finite language, derives a reader directly for a recognized family, or shows what further information a specified selection needs. [Open a four-role selection](examples/retained-selection.html)

## Follow one trial

A five-position record reads `oak, ash, oak, elm, ash`. A second description groups positions by their common label. Select trial 3, counting from zero. Its block is initially `{3}`. After ash and elm both become wet, trial 3 belongs to `{1,3,4}`. The figure keeps the trial visible in each reading. In the reverse direction, reading the unique block containing each position recovers the record.

Run from the repository root with Python 3.10 or later. The launcher resolves example paths within the engine. The HTML opens offline.

```sh
python3 tools/dm.py run natural_correspondences examples/trial-positions.json examples/trial-selection.json /tmp/position-reading.json --html /tmp/positions.html
python3 tools/dm.py check natural_correspondences examples/trial-positions.json examples/trial-selection.json /tmp/position-reading.json
```

## Discover the pairing before drawing it

An incoming packet can carry either an ordered pair of ports or one port. A second system puts a single port under tag 0 and a two-position record under tag 1. The descriptions give these constructors independently. The solver finds exactly two natural alignments. Both must carry a pair to tag 1, while its positions can be kept or exchanged. A merger identifying the two ports erases that distinction. Requiring the literal source tags to survive rules out both alignments.

```sh
python3 tools/dm.py run natural_correspondences examples/packets.json examples/packet-selection.json /tmp/packet-reading.json --html /tmp/packet.html
python3 tools/dm.py check natural_correspondences examples/packets.json examples/packet-selection.json /tmp/packet-reading.json
```

Change `alignment` from 0 to 1 in the query to inspect the other choice. To start from the right, use `{"side":"right","item":[1,["north","south"]],"alignment":1}`. Omitting the index selects the first admitted alignment. The output reports the total family of choices in `alignment.solutions`. A request with no selected item can use an empty query. [Packet descriptions](examples/packets.json) · [Selection and merger](examples/packet-selection.json)

## Decide what a reader must retain

One native trial can be a singleton, an ordered pair of distinct entries or an unordered colored triple of distinct entries. When two labels of a triple merge, the majority law writes the repeated entry first. The mixed law writes it first for red and second for blue. Thus two histories can produce the same source pair and different target pairs. Changing both target colors to put the repeated entry second makes pair reversal a natural reader.

Iterate the construction twice. In a **synchronized history**, each node takes two disjoint copies of its left subhistory and one copy of its right subhistory, with the copies receiving the same colors and identifications. The colors independently decide the local exchanges. The query gives the expanded binary source leaves and selects a reachable partner by rank. A stage records an actual realizing color at each binary address. The native law applied to the two identified copies and the third subhistory reproduces the displayed source and partner. This promise also permits every later map on the displayed labels. Arbitrary prehistories of the same binary source can leave a colored triple on the target side. They require a larger set of partners. [Mathematical scope and checked counterexample](../../../archive/docs/research/addressed/Q145.md)

```sh
python3 tools/dm.py run natural_correspondences examples/collision-laws.json examples/retained-selection.json /tmp/role-reading.json --html /tmp/roles.html
python3 tools/dm.py check natural_correspondences examples/collision-laws.json examples/retained-selection.json /tmp/role-reading.json
```

For four distinct labels the eight possible whole partners need three bits with the source visible. Identify corresponding leaves of the two halves and there are four partners; identify all leaves and only one remains. At each unordered subtree type, multiply the child counts, then double only when their types differ. A code names exactly one partner. The file records the actual terms, the selected rank, the reverse rank for exchanging the views and the smaller code after each merger.

If the user needs to recognize only the *outer constructor* after any later identifications, one bit initially suffices in this example. Set `readout` to `outer_constructor` on four binary roles. The engine compares every current partner on every partition of the current labels. Each partition represents one possible future identification up to renaming. The resulting equivalence classes are exactly the distinctions this policy must retain. A separating merger for every competing class exhibits a later visible difference. [Source laws](examples/collision-laws.json) · [Selection and two mergers](examples/retained-selection.json)

## Input and guarantees

A source has `left` and `right` constructor expressions. Labels in selections and label maps are strings. Named positions start at zero. The optional Boolean `preserve_colors` requires structural types to survive, including a sum's tag, native triple colors and product roles. The optional Boolean `preserve_positions` requires exact position values for matching flat record or block descriptions. All unspecified structural decisions are made within the stated constructor language.

| Constructor | Native item and behavior |
| --- | --- |
| `{"kind":"atom"}` | A label. |
| `power` or `blocks` with `degree` and one child in `args` | A fixed-length list of child items, or a partition written as `[[positions, child], ...]`. The block labels must be distinct, and their position sets must partition the named positions. Mergers unite the corresponding blocks. |
| `sum` or `product` with two children | A sum item is `[tag, item]` for tag 0 or 1. A product item is `[leftItem,rightItem]`. |
| `triple` with one child and a `mode` | Items have `kind` equal to `singleton`, `ordered_pair` or `unordered_triple`. Supply `label`, `first` and `second`, or `color` and three distinct `labels`, respectively. Modes are `majority`, `mixed` and `reverse`. |
| `iterate` with `height` and `mode` | Apply the stated triple constructor repeatedly to labels. Uniform collision effects give a canonical reader on all native terms. Paired majority/mixed iteration exposes the synchronized-history query above. |
| `multiset` with `degree` at least 3 and a `palette` | Each color has an output-to-input role `permutation`. A bag has total weight 1+…+degree. When the remaining weights are exactly 1,…,degree, the bag emits the color's permuted word. A later collision in the word erases its order. |

For two colored multiset descriptions of the same degree with the same color names and `preserve_colors:true`, give `word` as a list of distinct labels and `color` as the selected native history. The tool builds a full-support bag for each color and a merger making all their source words equal. It lists the different target words and the exact bits required to preserve the whole partner. Only the actually emitted permutations contribute. An equal relative permutation for every color gives a natural bijection on all native items. In the three-color example two colors emit the same cyclic shift. Its two distinct readings require one bit, even though the abstract cyclic group has three elements. [Three-color source](examples/color-laws.json) · [Selected word and collision](examples/color-selection.json)

In other finite-support cases, the solver computes full-support shape tables up to the bounds determined by the source syntax. It searches the bijections compatible with every permutation and every surjection of those supports, subject to the requested type policy. Every admitted item is the inclusion of one of these shapes, so these squares decide naturality for all finite label sets. Enumerating the tables and bijections can be factorial or worse. Paired flat records with named positions bypass the search and group their item directly. A position's partner is obtained from its block; this implementation scans a record or the block list to recover all positions.

In a generic query, `side` selects the direction, `item` is a native item, and `maps` lists label maps in order. Every map must cover the current support. On named positions, `position` optionally follows one trial. In a synchronized binary query, `leaves` has length 2^height, `rank` selects a whole partner, and `maps` transports that choice. The factored tree code builds a number of records linear in the expanded binary tree and avoids enumerating whole partners. The independent checker enumerates all partners for up to eight leaves, checks the recurrence throughout larger charts and checks selected rank and inverse. Checking a finite-support alignment uses a second interpreter and complete finite search; reading back selected native terms shares the parser and native map operations with the producer. Costs of this implementation include rebuilding the support tables, reading the actual displayed terms, redrawing the source and partner, and writing the evidence for each step. The bit bound concerns retained selection information with the current source available. [Proofs and independent review](../../../archive/docs/research/addressed/Q145.md)
