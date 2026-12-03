# Independent layers for finding a compatible pair

A public Boolean relation specifies which left and right names are compatible. Two contributors each know their own membership row. Compile the relation once, let each contributor draw their row separately, and register the grids. A reader can inspect the two bits at any public data address. The reader’s task is to return selected names joined by the relation, establish that no such pair exists, or verify a named pair.

## Try a five-name example

Run these commands from the repository root with Python 3.10 or later. The unified command resolves the example path relative to this engine.

```sh
python tools/dm.py run independent_layers examples/compatibility.json -o /tmp/layers.json --svg /tmp/layers.svg
python tools/dm.py check independent_layers examples/compatibility.json /tmp/layers.json
python tools/dm.py test independent_layers
```

The example initially selects left name 3 and right name 2. Address 5 gives two positive block summaries. Within that block, address 2 confirms left name 3 and the presence of a compatible right name. The public relation has a single neighbor for 3. Address 8 confirms that original right name 2 is selected. The five observations appear below the complete grids. Headers, frames and padding occupy real cells. Purple at a block summary alone would leave the endpoints unresolved. [Example input](examples/compatibility.json) · [Full-size drawing](examples/compatibility.svg)

![Two independent 56-cell drawings and their paired observations for witness (3, 2).](examples/compatibility.svg)

| State | Reader result | New find probes |
| --- | --- | ---: |
| Initial rows | Witness (3, 2) | 5 |
| Replace the left row with {5} | No compatible pair | 2 |
| Add the public edge (5, 2) | Witness (5, 2) | 3 |
| Remove name 2 from the right row | No compatible pair | 1 |

Named verification reuses the first five observations. Acquiring the full raw right strip then costs four additional probes, bringing the six-operation total to 15. Use `--scene 2 --svg /tmp/edited.svg` to draw the state after adding the edge. The JSON contains every full grid, cache and observation in order.

## Supply a relation and two rows

| Input | Meaning |
| --- | --- |
| `relation` | Nonempty square binary matrix. Entry at row *a*, column *b* permits the pair (*a*, *b*). Names run from 1 to *n*. |
| `left`, `right` | Two full arrays of *n* binary membership values. Each loader sees its own row and the public convention. |
| `questions` | List of `"find"`, `{"task":"verify","pair":[a,b]}`, or in fanout mode `"acquire_right"`. Defaults to one find. |
| `mode` | Defaults to `fanout`. Static choices appear below. |
| `height`, `public_format` | Fanout parameters. Height ranges from 1 through max(1, ⌈log₂ *n*⌉). The public relation uses `sparse`, `dense` or `auto` storage. |
| `k` | Public maximum number of consecutive runs of ones on each row for `runrank` or `auto`. A loader checks the promise. |
| `changes` | In fanout mode, an ordered list of `replace` (side and row), `flip` (side and name), or `relation` (pair and binary value). Each takes optional `queries` with the same task syntax. A relation edit may choose a new `public_format`. |

Fanout stores left interval ORs, right interval ORs over the transformed row *C*(*B*) = {*a* ∣ some selected *b* satisfies *R*(*a*, *b*)}, and an original-name strip. Interval sizes are powers of the least integer *b* ≥ 2 with *b* raised to the requested height ≥ *n*. A zero on either side rules out the interval. Two positive interval bits justify searching below it. An agreeing leaf establishes a compatible left name, and a probe at an original right name binds a witness. The reader receives the convention, probes and earned cache. Raw audit rows and private updater counts are available to the checker.

A complete acquisition observes the original right strip and pays to construct its index. Replacing one layer discards its old observations. A compatibility edit preserves the left drawing and the raw right strip. The reader can retain a fully acquired right strip and rederive its summaries under the new relation. Each resulting scene records which earlier operation earned the reusable evidence.

| Static layout | What the data addresses hold |
| --- | --- |
| `bitmap` | One membership bit per name on each side. |
| `edges` | One site per compatible pair, with its two endpoint bits. |
| `relationtree` | Binary interval summaries and original-name selection. |
| `rectangles` | A forest over classes of equal nonempty relation rows and their common neighbor sets. |
| `runrank` | Fixed-width rank among all rows satisfying the public run bound. Decoding uses exact integer arithmetic. |
| `auto` | A static layout chosen from the run promise and public relation before loading either row. |

## Interpret the costs

A probe reads one registered address and returns two bits. Fanout uses a linear number of drawing cells and has an *O*(*n*) cold search for any explicit relation. A bitset word, a source-row read, a public neighbor test, a private counter update and a two-name output each have their own units. The output records the four costs of retaining a fanout layer separately in its metrics: complete grid, payload mirror, Gray/parity updater bits and occupancy counters. Snapshots, reader caches and rendered copies incur further costs. The explicit relation costs *n*² raw entry reads at compilation. Sparse storage keeps both indexes of exceptions to equality-or-successor. Dense storage keeps packed matrix words. Automatic selection minimizes their packed representation sizes, with sparse preferred on ties.

For a specific warm workload, the parameter has an optimal interpretation. Take even *n*, compatibility *b* = *a* or *a* + 1, and a fully acquired right row of all even names. The next unknown left row is empty or an odd singleton. Under a visible one-edit budget *u* ≥ 1, the optimal worst-case number of new paired probes for exact deterministic readers is Θ(*d n*<sup>1/*d*</sup>) with *d* = min(*u*, ⌈log₂ *n*⌉). Each singleton gives a distinct witness. Relative to the empty drawing its probe transcript can contain at most *u* changed responses, so the *n*/2 + 1 distinct results require at least that many distinguishable transcripts. Height *d* attains the bound by following a positive block at each level. The estimate assumes a canonical drawing, an unchanged partner, and initial evidence independent of the new left row.

Private Gray counters support local deletion even when a summary remains positive. On the sparse pure equality-or-successor relation, both sides admit *O*(height) local word work in the in-place update API. The replayed CLI sequence retains snapshots and charges for them. Dense enumeration, arbitrary relation degree and full replacements carry their own costs. The native tests exercise the in-place path with retained arrays restricted to indexed access. [Fanout implementation](fanout.py) · [Local update checks](check_updates.py)

## Check what the observations establish

The checker matches the requested rows, relation, edits and questions, rebuilds the layout and both grids, and follows cache and probe provenance. For *n* ≤ 6 it enumerates all legal rows consistent with the observations. On larger fanout layouts it uses monotone OR supports. A positive result binds observed original memberships and a public edge. A negative result must rule out every possible compatible pair. The static checker also handles complete rank codes. Some runtime counters describe the producing implementation, while endpoint-dependent data writes, packed capacities and observations can be recounted from the saved scenes. [Fanout checker](independent_dynamic_check.py) · [Static checker](independent_check.py)

To compare bitmap search, packed run ranks, symbolic word joins, endpoint joins and a known partner catalogue on fixed warm workloads, run the following from this engine directory. The resulting report charges the stored knowledge, its acquisition and replacement work for each method.

```sh
python warm_comparison.py --sizes 16 --out /tmp/layer-comparisons
```
