# Choose a diagram across equivalent presentations

A learner wants to read the parity of the first $j$ bits of a word and flip a named bit $x_i$. The source may store either the raw bits or their cumulative parities $p_j=x_1\oplus\cdots\oplus x_j$, with $p_0=0$. Either description determines the whole word, since $x_i=p_{i-1}\oplus p_i$. But the source data structure, the diagram the learner will use and the work of keeping both current are three different design decisions.

From the repository root, generate and check the four-bit design, then open `diagram.html` in the output directory. Use a fresh output directory on each run.

```sh
python3 tools/dm.py design tools/engines/task_display_discovery/examples/parity.json --out /tmp/parity-display
python3 tools/dm.py check task_display_discovery examples/parity.json /tmp/parity-display/certificate.json
```

The brief supplies the meaning of the queries, edits and admissible summaries, along with their budgets. It supplies no tree or route. Try the same brief with `presentation` changed from `raw-bits` to `cumulative-parities` and inspect the separately reported source-maintenance writes. [Four-bit input](../../tools/engines/task_display_discovery/examples/parity.json)

## Derive a representation for the task

Allow one mutable display cell to store the parity of any contiguous interval. Draw a vertex at each prefix boundary $0,\ldots,n$. An edge $(a,b)$ represents one cell holding $p_a\oplus p_b$, the parity of bits $a+1$ through $b$. Reading the edges along a path from $0$ to $j$ gives the prefix parity because each internal prefix value cancels twice. Flipping bit $i$ toggles the cells on edges with $a<i\le b$. These visible operations specify exactly how a learner or a machine can use the diagram.

For four bits, one derived design has edges $(0,1),(0,2),(2,3),(2,4)$. On the word `1011` their cell values are $1,1,1,0$. To read the full prefix, follow $0\to2\to4$ and take $1\oplus0=1$. To flip the third bit, toggle the two cells on $(2,3)$ and $(2,4)$. The new word is `1001` and the same path now reads $1\oplus1=0$.

![The prefix-4 read uses tree edges 0–2 and 2–4. Flipping bit 3 changes edges 2–3 and 2–4.](../../guide/figures/interval-parity-tree.svg)

| Design chosen for four bits | Worst prefix read, in inspected summary bits | Worst raw-bit edit, in changed summary bits |
| --- | ---: | ---: |
| Store the four prefixes | 1 | 4 |
| Store the four intervals above | 2 | 2 |
| Store the four individual bits | 4 | 1 |

These are all the undominated cost pairs in this model. The guarantee includes redundant sets of interval summaries and deterministic readers that choose their next inspection adaptively. To recover every prefix, the interval graph must connect every vertex to zero. Even when every inspected cell reads zero, the probed edges must connect zero to the requested prefix. Otherwise all prefix values in its disconnected component could flip, preserving those observations and changing the answer. Thus the shortest path length is a lower bound on inspections, and the number of interval edges spanning a position counts the bits its edit must change. Taking a shortest-path spanning tree preserves the distances and can only remove edges from those cuts. Hence it suffices to compare the 125 labelled trees on five vertices. No interval-summary implementation gives both one inspection and one changed bit in the worst case. This obstruction is specific to the allowed meaning of a cell and the two requested operations.

## Charge the source and the display separately

After loading, the two equivalent input formats admit all the same interval designs. Four mutable summary bits suffice for the balanced design. The explicit unshared route lists and directories of the supplied implementation also occupy static storage. If the editor keeps a raw source array current, flipping its first bit costs one source write in addition to maintaining the summary. If it keeps a source array of all four prefix parities current, exactly four source entries change on that same command. Discarding the loaded source removes that synchronization obligation. The reported summary-write bound then describes the diagram itself.

A smaller finite-table example checks this comparison directly. Run the command below and read `comparison.json` and the separate certificates. Both two-bit presentations meet the same post-loading budget. Reading the second prefix directly from the supplied source takes two inspections on the raw side and one on the cumulative side. Maintaining the first-bit flip changes one source cell on the raw side and two on the cumulative side.

```sh
python3 tools/engines/task_display_discovery/compare_presentations.py tools/engines/task_display_discovery/examples/presentations.json --out /tmp/source-comparison
```

For other subjects, give the translation on states, the meaning of answers and how requests act. A claim of equal post-loading bounds also needs the same attainable designs and tariffs on both sides. A simulation with an overhead in only one direction instead gives a one-way upper bound. Include initialization, temporary space, immutable code and tables wherever those are charged. None of these inspection bounds measures human reading time.

## Other tasks with constructive guarantees

- **Finite states and a budget.** Given explicit finite states, queries, total updates and bounds on mutable binary cells, query probes, edit probes and writes, the solver searches for a faithful display interpretation and adaptive routines. Multiple display configurations can represent one state. The checker validates an implementation or an obstruction across the allowed interpretations. In this executable profile immutable code and computation between probes are free. The source is unavailable to the online reader after loading. For the three perfect matchings of four labels, asking who is paired with label 0 distinguishes all three states. At least two binary cells are needed. The output shows a cell program for reading the partner and exchanging labels under the supplied budgets. [Matching input](../../tools/engines/task_display_discovery/examples/four-point-matchings.json)
- **Join and meet.** For a finite distributive lattice, the designer can supply operation tables or the poset whose ideals form the lattice. A partition of the join-irreducibles into chains gives one cut coordinate per chain. An antichain of the same size proves minimum dimension for coordinatewise join and meet. An $m$-element antichain already has $2^m$ ideals, so materializing operation tables from the poset can cost exponentially more while yielding the same minimum dimension.
- **Membership after appending a letter.** For a finite list of forbidden substrings, build a transition diagram and remember the current node. To avoid `aba`, four different histories need four distinct states: the empty word, `a`, `ab` and `aba`. Appending `a`, for example, separates `ab` from `a`. The complete product check establishes correct answers on words of every finite length. Minimality assumes a deterministic append-only monitor with no rereading of the word. The finite forbidden-pattern description matters. Even with the promise that a language is regular, a general terminating program for testing word membership need not let a second algorithm decide whether one monitor state suffices.

A completed negative certificate rules out designs in its stated class. A resource interruption leaves the question undecided. [Choose a mathematical method](../methods.md)
