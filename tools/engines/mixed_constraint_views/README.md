# Inspect coupled Boolean constraints

Which values remain possible for one variable after you fix another? Supply Boolean truth tables on a tree. The inspector finds parity laws, implications and fixed bits before you select anything. It draws an exact cut coordinate when it can prove one from the tables. Every valid input supports selection, commitment, withdrawal, a feasibility decision and a source-checkable selected domain.

## Try the relay

From the repository root, run these commands with Python 3.10 or later.

```sh
python3 tools/dm.py run mixed_constraint_views examples/relay.json --commit inlet=0 --select lamp --out /tmp/relay.json --svg /tmp/relay.svg
python3 tools/dm.py check mixed_constraint_views examples/relay.json /tmp/relay.json
python3 tools/dm.py test mixed_constraint_views
python3 tools/engines/mixed_constraint_views/app.py --port 8765
```

Open [the local inspector](http://127.0.0.1:8765) to edit the relay or load your own JSON. Click a factor for its exact source rows. The SVG depicts the initial source and the cut axis. The browser updates its highlighted range, excluded cuts, commitments and selected-variable proof after each change. All tabs connected to the same server edit one shared state.

The [relay source](examples/relay.json) gives only four tables and their edges. Their conjunction orders five bits as `inlet ≥ gate ≥ arm ≥ latch ≥ outlet`. A legal state has a prefix of ones, and its length $t$ ranges from 0 through 5. The two parity tables uniquely determine the indicators. The lamp is zero exactly at $t=2$, where gate and arm differ. The alarm is one exactly at $t=3$, where arm and latch differ. There are six completions.

With `inlet=0`, only $t=0$ survives. The command returns `"domain": [1]` for the lamp and a witness with both gate and arm zero. In the inspector, withdraw the inlet commitment and set the lamp to zero. Select the alarm to see its forced zero. Commit the alarm to one. Both commitments stay on screen, and their cut requirements $t=2$ and $t=3$ explain the refusal. Withdrawing either restores a completion. The same checked coordinate supports every step.

![The five ordered relay states above their order and parity tables.](examples/relay.svg)

## Supply tables and inspect the answer

The top-level `nodes` array contains one or more objects. Each has a distinct string `id`, a `vars` array of one to four distinct variable names and a `rows` array of bitstrings in that column order. Rows denote a set. The `edges` array contains pairs of node IDs forming a tree. Nodes containing any given variable must form a connected subtree. Equal variable names denote a common bit. Adjacent scopes may be disjoint. An empty table makes the whole input infeasible.

Use an absolute path for your own input with `dm.py`. Repeated `--commit NAME=BIT` and `--withdraw NAME` operations run in the order supplied. Setting an already committed name replaces its value. The inspector's selected-bit tests instead ask if an additional literal is compatible with the entire current commitment map. The CLI prints JSON by default. `--out` saves it and `--svg` exports the static source drawing. With no edits, the answer describes the initial source. By default it selects the first variable in the normalized first node.

- `metadata.nodes` lists each table's affine equations, implications, fixed bits and equality checks against the full truth set. A displayed XOR or implication system replaces a table only when it defines every allowed row exactly.
- `domain` gives all attainable values for `selected`. An empty list proves global inconsistency. `one_witness` supplies one complete assignment when feasible.
- For `mode=ruler`, `evidence.model` lists the state chain, flag formulas and source groups. Each state at index $j$ has value $[j<t]$. Each flag has value $b\mathbin{\oplus}[t=p]$ for its derived bit $b$ and position $p$. The checker compares each group's entire truth set with its proposed replacement and checks coverage of the chain, flags and source factors. It then checks the decision and both selected-bit proofs.
- For `mode=joint_separator_dp`, `evidence` contains the directed messages on **whole shared tuples**. The checker verifies each recurrence from source rows, including missing separator supports. It projects the verified surviving rows at the selected variable's owner to check the domain. This also handles empty tables and single-node inputs.

The recognizer tries order triples with affine flags and disjoint adjacent pairs whose join admits a reversible elimination onto such a chain. An ambiguous or unsupported rewrite uses the joint-separator solver. The task, tree, shared identities and editing operations are supplied. The local laws, order, flag roles and valid consequences are derived. A symmetry of one table alone gives no license to edit the other tables.

## Recover the same cut after rewriting the source tables

A redundant table can leave all named assignments intact while hiding the adjacent pairs used by the local compiler. When the intended drawing is a chain of state bits plus flags that deviate at one interior cut, the following optional command decides whether the entire solution set admits that drawing, across all valid tree factorizations on the same named bits.

```sh
d=tools/engines/mixed_constraint_views
python3 "$d/semantic_cut.py" "$d/examples/relay.json" --out /tmp/relay-coordinate.json
python3 "$d/semantic_cut.py" "$d/examples/relay.json" --check /tmp/relay-coordinate.json
```

With $v$ variables the drawing has at most $v+1$ cuts. Count completions on the tree, stopping the count at $v+2$. When the count permits a cut, list just those completions and try ordered endpoint pairs. State bits switch from zero to one along the chain. Every other bit has the same value at both endpoints and changes value at exactly one interior position. A successful coordinate generates distinct assignments, satisfies the original rows at every cut and accounts for the entire counted solution set. The checker verifies these facts directly. On the relay this recovers six positions and both flags. Tied valid drawings may differ. The search prices extra loading work to obtain a guarantee that the faster local rule search cannot make.

## Compare the same commitment

In the [alternating path](examples/mixed_4.json), pair $i$ imposes odd parity on $(x_{i-1}, y_i,z_i)$ and $y_i\ge z_i\ge x_i$. The four allowed assignments of the joined pair give $x_{i-1}\ge z_i\ge x_i$ and $y_i=1\oplus x_{i-1}\oplus z_i$. Every link is needed to rule out the endpoint pair. On a path of $m$ pairs the derived chain has $2m+1$ states. After committing $x_0=0$, inspecting $x_m$ gives $\{0\}$. Actually committing $x_m=1$ keeps both literals and demands $t\le0$ and $t\ge2m+1$.

```sh
d=tools/engines/mixed_constraint_views
python3 "$d/compare.py" "$d/examples/mixed_4.json" --setup x0=0 --edit x4=1
python3 tools/dm.py run mixed_constraint_views examples/matched_weaken_parity.json --commit x0=0 --commit x4=1 --select x4 --out /tmp/parity-change.json
python3 tools/dm.py check mixed_constraint_views examples/matched_weaken_parity.json /tmp/parity-change.json
```

| Reader | Cost of the second edit |
|---|---|
| Eager tree DP | Exactly $2m-1$ original-edge message masks change, across $3m-1$ feasibility bits. At $m=4$ these counts are 7 and 11. The earlier domain probe can already be answered in constant work. |
| Certified cut index | A state commitment restricts an interval of cut positions. A flag permits or excludes one position. The range-update tree maintains their intersection in $O(\log m)$ records per edit. |
| Balanced generic path DP | A leaf stores the relation between its two joint separators. Balanced Boolean matrix products compose them. The edited owner and its ancestors need $O(\log m)$ recomputations. Branching inputs use exact tree DP. |

The logarithmic improvement over eager storage applies to materializing every original-edge message. Generic balanced DP matches it on the same family. All three readers can use the same cut proof after preprocessing. The comparison reports source loading, preprocessing, initialization, the first commitment, its nondestructive domain probe, the actual second edit, the subsequent query and the proof costs separately. Packed value counts describe different data structures. Name text, source and proof storage, index fields and output must be counted as applicable. These counters describe logical record work.

With bounded table arity, the source audit takes $O(N)$ local record work for $N$ factors, plus identifier handling. Finding a cut proof scans the $c$ current commitments. A crossed-bound refusal checks two reasons against a previously checked coordinate and validated commitments. A positive cut must satisfy all $c$ commitments. The browser also displays all $c$ entries. Explicit witnesses and complete source proofs can require linear output even after a cheap edit. A fresh cold check reads the original tables.

Adding one allowed row to either interior factor admits exactly one completion of the previously incompatible endpoint commitments. In the examples, the strict [odd-parity law is weakened](examples/matched_weaken_parity.json) or the [order law is weakened](examples/matched_weaken_order.json). For a two-factor test where each endpoint is individually possible, compare the [even-parity and order pair](examples/pair.json) with the [same pair after adding one row](examples/pair_changed.json) under `--commit x=1 --commit w=1`. The original refuses and the changed source admits $(x,y,z,w)=(1,0,1,1)$.
