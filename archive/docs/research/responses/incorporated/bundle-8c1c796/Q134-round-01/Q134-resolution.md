# Q134 resolved: exact diagrams discovered from Boolean tables

## 1. Result and deliverables

There is a working construction on the stated input contract. It discovers exact local equations and implications from allowed tuples, certifies useful compositions, and compiles a recognized monotone relation to an editable cut diagram. Every other valid input uses exact joint-separator tree dynamic programming. Empty tables produce an explicit contradiction.

The structural guarantee is precise. On the unbounded mixed family `F_m` defined in §6, all completions have a bijective cut coordinate. Every source factor is essential to a particular endpoint refusal. After a linear source audit, the same equivalence explains later choices. An index changes logarithmically many records per commitment or withdrawal. In contrast, maintaining every current directed message in an eager tree-DP store changes linearly many records on the exhibited edit. A DP implementation given the same structural index can match the logarithmic bound. There is no claimed unrestricted time or memory advantage over exact DP.

The executable package includes:

| File | Purpose |
|---|---|
| `engine.py` | Input validation, relation discovery, exact joint-separator DP, cached row witnesses, incremental edits, independent certificate checker, CLI |
| `structure.py` | Exact local and adjacent-pair rewrites; independent proof checking; cut coordinates and dynamic index |
| `app.py`, `viewer.html`, `view.py` | Local interactive inspector and source-derived SVG drawing |
| `fixtures.py`, `examples/*.json` | Complete executable inputs, including both requested tables and their modification |
| `tests_engine.py`, `tests_structure.py` | Exhaustive, randomized, transformation, mutation, depth and degree tests |
| `verify.py`, `verification.json` | Reproducible independent checks and resource measurements |
| `certificates/*.json` | Sources, commitments, independently checked DP evidence, and structural evidence when recognized |
| `diagrams/*.svg` | The supplied pair, modified pair, and a longer mixed tree |

Use Python 3.10 or later; the delivered program uses only the standard library.

```bash
python verify.py
python app.py --port 8765
```

Open `http://127.0.0.1:8765`. Load a built-in case or a JSON input. Select a variable; commit `0`, commit `1`, or withdraw. A contradictory commitment is retained and the display reports that no completion survives. Withdrawing it recovers the remaining choices. Select any factor to inspect its rows and discovered laws. Certificate export provides source-checkable evidence. The witness command explicitly displays one assignment, rather than substituting that assignment for the solution set.

For a noninteractive check:

```bash
python engine.py examples/pair.json --commit x=1 --commit w=1 --select x
python engine.py examples/pair_changed.json --commit x=1 --commit w=1 --select x
```

The first command reports infeasibility. The second supplies the witness `(x,y,z,w)=(1,0,1,1)`.

## 2. Contract, semantics, and a fixed vocabulary

Let the supplied nonempty tree have node set `T`. Node `u` names a set `B_u` of one to four variables and supplies a relation `R_u ⊆ {0,1}^{B_u}`. Let `V` be the union of these sets. A commitment is a partial function `c : V ⇀ {0,1}`. Its completion set is

\[
\operatorname{Sol}(c)=\{a:V\to\{0,1\}:a|_{B_u}\in R_u\ (u\in T),\ a|_{\operatorname{dom}c}=c\}.
\]

Repeated printed variable names denote the **same variable**, not independent copies. Repeated source rows denote one member of the relation. A separator assignment is one function on the complete intersection of two adjacent variable sets. It is never replaced by a list of independent unary possibilities.

The implementation validates the tree and the running-intersection condition. An empty relation is valid input. A malformed graph or malformed row is rejected as outside the contract. An empty tree is outside the usual nonempty-tree convention used here; all variables belong to a supplied node.

### Drawing and inspection vocabulary

The vocabulary is fixed before any particular input is loaded:

1. Named variable marks; Boolean `0`/`1` marks; source-node references.
2. Incidence lines joining variable marks to an XOR equation. The displayed equation is `⊕ A = b` for an explicitly named subset `A` of at most four local variables.
3. Implication arrows `a → b`, meaning precisely `a ≤ b`. A separate fixed-bit mark means `a=b` for a displayed bit.
4. A complete allowed-tuple grid, with explicit column names, when a checked simpler depiction is unavailable. An empty grid is marked contradictory.
5. A tree edge labelled by **all** separator variables. Source-table panels and directed-message certificates are inspectable.
6. A finite ordered row of state marks, a cut axis, an interval highlight, excluded-cut crosses, commitment marks, and references to the local equivalences that justify this axis.
7. Inspection, variable selection, setting a commitment, clearing it, and expanding source evidence or one witness.

An XOR glyph is not an uncharged operation on an arbitrarily long equation: each incident variable mark is counted. A cut axis is not an uncharged depiction of an arbitrary relation: every state, coordinate mapping and proof record is constructed and retained. Its linear discovery and drawing costs are paid before it is reused.

At the algorithmic level, the fixed rules are truth-set comparison, conjunction on equal variable identities, existential projection, solving an exact affine definition, implication transitivity, and the one-cut theorem for a Boolean monotone chain. None requires a supplied family name, variable order, basis, visual role, or renderer selector.

### Resource units

The report separates:

- Source-table bit inspections during loading, discovery, editing, or checking.
- Scalar mark inspections in the declared algorithms. A scalar can be a Boolean support mark, a bounded separator index, or an integer counter of size `O(log N)` bits. Scalar counts are not hardware bit-access counts.
- Distinct changed records. A record counted twice during one edit is counted once in this column.
- Retained value bits, index/address bits, source/name text, and serialized output.

Here `N=|T|`; `|V|≤4N`. Reading or printing a long input name costs its length. An indexed coordinate costs `O(log N)` bits. A scalar-operation bound `O(log N)` can therefore be implemented with `O(log² N)` bit work by straightforward arithmetic; no constant-cost unbounded integer operation is assumed. Table indices have bounded width. Tests report the documented kernel counters, not Python interpreter instructions or elapsed time. Identifier bookkeeping, graph/index construction, and drawing/output are charged separately below.

## 3. How a feature earns its depiction

For every nonempty local relation on `k≤4` variables, enumerate every nonempty subset `A` and test whether `⊕ A` has a constant value on every allowed row. There are at most fifteen subsets. Enumerate every ordered distinct-variable pair and test `a≤b`; there are at most twelve. Test fixed bits as well.

A displayed fact therefore has a direct source check. It is not inferred from a chosen witness. Empty relations receive an explicit contradiction mark, rather than a misleading list of vacuously true laws.

Next, enumerate all `2^k≤16` local assignments and compare:

- the conjunction of discovered affine equations;
- the conjunction of implications and fixed bits;
- their conjunction;
- the supplied allowed set.

Only a conjunction proved **equal** to the supplied relation replaces the full table in the main local depiction. Otherwise, the table remains the exact depiction and the valid extracted facts remain inspectable auxiliary consequences. The renderer selects an independent subset of affine equations solely to reduce repeated glyphs; all derived equations remain available for checking. Its implication-arrow reduction preserves reachability.

This distinguishes discovering a useful law from merely identifying a familiar-looking table. It also prevents an affine hull or implication relaxation from being mistaken for the complete relation.

### Composition and reversible elimination

The compiler first tries exact order triples with exact affine definitions of adjacent differences. It then tries a second reusable rewrite:

1. For an edge whose two variable sets have union size four, join the two supplied tables on their common variable identities.
2. Consider eliminating a variable whose entire set of incident source nodes belongs to these two nodes.
3. Test whether projection onto the remaining three variables is exactly a descending Boolean order, under some permutation of those three variables.
4. Check that the eliminated bit is uniquely recovered by an exact affine equation using two consecutive ordered variables.
5. Retain both source references and the equality of the complete truth sets.

The implementation accepts this second rewrite only when eligible adjacent pairs give an unambiguous disjoint cover of the source factors. It may therefore reject some inputs that admit more elaborate structural descriptions. Rejection selects the exact fallback, not an approximation.

The resulting order edges must form a single chain. Every additional variable must have one verified affine definition at an adjacent state pair. The independent checker verifies every source group on **all** assignments, verifies that each source node is used exactly once, verifies every consecutive chain edge, and verifies every additional-variable definition. These checks prove both directions of the resulting global equivalence.

The compiler's actual recognizer does not test the strings `P`, `D`, `O`, `x`, `y`, or `z`. Those are labels in the examples only.

### Meaning under coupling

A local consequence remains true after coupling because every global solution restricts to an allowed row at that node. A local **operation** requires more care: preserving one relation does not establish that it preserves the conjunction. For example, toggling two arguments preserves even parity, but toggling `x,y` in the valid assignment `0111` produces `1011`, which the original order table rejects. The workbench checks commitments globally; it never advertises a local parity symmetry as an automatically valid global edit.

## 4. Exact fallback on every valid tree

Assign each commitment to one node naming its variable. This is a storage choice; running intersection and separator agreement enforce the same variable identity everywhere.

For an oriented edge `u→v`, let `S_uv=B_u∩B_v`, and let `C_u(r)` test commitments owned by `u`. Define

\[
M_{u\to v}(s)=\bigvee_{\substack{r\in R_u\\r|_{S_{uv}}=s}}
\left(C_u(r)\land\bigwedge_{w\in N(u)\setminus\{v\}}
M_{w\to u}(r|_{S_{wu}})\right).
\]

An empty separator has one assignment, the empty function. Thus its message has one feasibility bit, not zero bits.

**Correctness.** Delete the edge `uv`. Induct on the number of nodes on the `u` side. A satisfying assignment there gives a row `r` and each required incoming separator assignment. Conversely, choose a witnessing row and extensions supplied by the incoming messages. Running intersection ensures that variable sets in distinct branches intersect only through variables named at `u`, so these extensions agree wherever they must. This proves that `M` records exactly the extendible joint separator assignments.

A row at any node is globally viable precisely when it obeys its owned commitments and every incoming message. Therefore a viable root row decides satisfiability, and the selected variable's attainable values are the projection of the viable rows at its owner. If no completion survives, every selected domain is empty.

### Loading, updates, witnesses and certificates

The solver computes both message directions by two iterative tree traversals. It caches one source-row index for every surviving separator assignment. Choosing a viable row at a query node and following these indices produces one full assignment. The message masks, not these witness choices, describe which separator assignments survive.

A naïve implementation that separately scans all neighbors for each outgoing message can be quadratic on a star. This implementation instead caches, for each source row, the number of incoming messages that reject its projection. Excluding one neighbor subtracts that neighbor's contribution. Both initialization and a worst-case single edit use `O(N)` table/mark inspections even when degree is unbounded.

An edit changes the owning node's row filter, then propagates away from that node. A branch stops when its incoming feasibility mask does not change. Messages whose source side excludes the edited owner remain reusable. Withdrawals use the same exact recurrence. Changes to a cached witness with an unchanged mask do not force additional feasibility propagation.

The certificate exports every directed joint support set, each retained row witness, the commitments, and the viable root rows. A separate checker recomputes the recurrence from source tuples and checks **both** listed supports and missing supports. Checking witnesses alone would not certify refusal. Dependencies in the recurrence terminate at leaves, so a complete certificate satisfying these equations is the unique exact tree-DP result.

The application uses bulk initialization when producing a source certificate from a cut-index state: it applies all current commitments before the two passes. Thus exporting after many edits costs `O(N)`, rather than replaying up to `|V|` linear updates. Outputting a full witness or a full certificate is linear in its output size.

The separator recurrence is the standard join-tree message construction; the particular implementation and all correctness arguments needed here are supplied above. For primary background, see Rina Dechter, *Tractable Structures for Constraint Satisfaction Problems*, the cluster-tree elimination discussion ([primary source](https://ics.uci.edu/~csp/r139.pdf)).

## 5. The discriminating pair, completely resolved

### The first table alone

\[
P(x,y,z)=\{000,011,101,110\}
\quad\Longleftrightarrow\quad x\oplus y\oplus z=0.
\]

The equation holds in all four rows and has exactly these four solutions. Any two bits determine the third. There is no nontrivial positive-variable implication between distinct arguments. Toggling any chosen pair of arguments preserves this local relation.

### The second table alone

\[
D(y,z,w)=\{000,100,110,111\}
\quad\Longleftrightarrow\quad w\le z\le y.
\]

The two adjacent inequalities admit exactly the listed four rows. The relation has a one-cut depiction in the order `y,z,w`. Its valid positive implications include `w⇒z`, `z⇒y`, and the derived `w⇒y`. No nonempty affine equation is constant on these four rows: successive rows differ in one new coordinate, so a constant equation must have zero coefficient on each coordinate.

### Their join

The complete set of solutions, in the order `(x,y,z,w)`, is

\[
\{0000,1100,0110,0111\}.
\]

The same builder recognizes the chain `y≥z≥w` and the adjacent-difference bit `x=y⊕z`. If `t∈{0,1,2,3}` counts leading `1`s in that chain, then

\[
x=[t=1],\qquad w=[t=3].
\]

This is an exact source-level editable distinction discovered before the user selects a variable.

- `x=1` is feasible, with witness `1100`.
- `w=1` is feasible, with witness `0111`.
- Together they demand two distinct values of the same cut, so they are infeasible.

An expanded source proof says: `w=1` forces `z=y=1`, and parity then forces `x=0`.

**Reuse for a second choice.** Commit `w=1`; the displayed domain of `x` is `{0}`. An attempted `x=1` gives an explicit inconsistent state. Withdraw `w=1`; the remaining `x=1` sets `t=1`, yielding `y=1,z=0,w=0`. The same verified cut mapping supports both decisions.

### The added row

After adding `011` to `D`, the joint solution set acquires exactly

\[
(x,y,z,w)=(1,0,1,1).
\]

The implication `z≤y` fails on that new row. Consequently, the old exact order certificate and cut description are rejected. The table fallback retains the valid implication `w≤z`, computes the complete joint separator messages, and accepts `x=w=1`. The modified row changes the inference; it does not merely recolor the original drawing.

## 6. An unbounded mixed family in which every factor matters

Name the family **`F_m`, the alternating odd-parity/order path**, for every `m≥1`. Introduce distinct variables

\[
x_0,\ldots,x_m,\quad y_1,\ldots,y_m,\quad z_1,\ldots,z_m.
\]

For `1≤i≤m`, supply

\[
O_i(x_{i-1},y_i,z_i)=\{001,010,100,111\},
\qquad
D_i(y_i,z_i,x_i)=\{000,100,110,111\}.
\]

The supplied factor tree is the path `O₁–D₁–O₂–D₂–…–Oₘ–Dₘ`. Within each pair, the separator is the joint pair `{y_i,z_i}`; between pairs it is `{x_i}`. The running-intersection condition holds. Both relation kinds grow with `m`.

### Exact local derivation

`O_i` yields the source-derived equation

\[
x_{i-1}\oplus y_i\oplus z_i=1.
\]

Joining it to `D_i` gives exactly the following rows:

| `x_(i−1)` | `y_i` | `z_i` | `x_i` |
|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 |
| 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 0 |
| 1 | 1 | 1 | 1 |

Therefore the pair is equivalent to

\[
x_{i-1}\ge z_i\ge x_i,
\qquad y_i=1\oplus x_{i-1}\oplus z_i. \tag{1}
\]

Projection gives precisely an order triple, and the eliminated bit is uniquely recovered. This is exactly the generic adjacent-pair rewrite, not a supplied interpretation of either table.

### Global bijection

Concatenate the derived states:

\[
s=(x_0,z_1,x_1,z_2,x_2,\ldots,z_m,x_m).
\]

By (1), `s₀≥s₁≥…≥s₂ₘ`. Every such Boolean sequence has a unique cut `t∈{0,…,2m+1}` such that `s_j=[j<t]`: once a bit is `0`, every later bit must be `0`. Conversely, every such cut yields a monotone sequence. Equation (1) then determines each remaining bit uniquely:

\[
\boxed{x_j=[2j<t],\quad z_i=[2i-1<t],\quad y_i=[t\ne2i-1].} \tag{2}
\]

Thus **all** completions are in bijection with `2m+2` cuts. This does not enumerate witnesses and then mistake them for a semantic rule; source equivalence proves exhaustiveness and uniqueness.

For `m=1`, the implementation can choose the equivalent chain `y₁,z₁,x₁`, recovering `x₀` as its flag. This permitted tied layout changes cut ordinals, not assignments or resource bounds. The independent tests compare denoted assignment sets.

### The growing joint refusal

The commitments `x₀=0` and `xₘ=1` are each feasible alone. Together, (2) requires both `t≤0` and `t≥2m+1`, which is impossible.

Every one of the `2m` source factors is essential. Here is a stronger statement than deletion: changing one specified tuple membership in **any** factor makes this same endpoint pair feasible.

Choose a location `j` and set `x_i=0` for `i<j`, `x_i=1` for `i≥j`.

- Before location `j`, use `(y_i,z_i)=(1,0)`. Both source tables then hold with the adjoining `x` bits zero.
- After location `j`, use `(y_i,z_i)=(1,1)`. Both source tables then hold with the adjoining `x` bits one.
- If `O_j` is changed by adding `011`, use `(y_j,z_j)=(1,1)`. The added row is now allowed by the modified `O_j` table, and `D_j` uses `111`.
- If `D_j` is changed by adding `101`, use `(y_j,z_j)=(1,0)`. `O_j` uses `010` and the added order row permits the upward transition.

Every unchanged factor is satisfied. This establishes dependence on both structures at every stage. The scaling does not come from appending irrelevant nodes.

### Arbitrary commitments and reuse

Equation (2) translates all variable commitments into exact constraints on the same cut:

| Commitment | Equivalent cut constraint |
|---|---|
| `x_j=0` | `t≤2j` |
| `x_j=1` | `t≥2j+1` |
| `z_i=0` | `t≤2i−1` |
| `z_i=1` | `t≥2i` |
| `y_i=0` | `t=2i−1` |
| `y_i=1` | `t≠2i−1` |

Before selection, the builder can already expose `x₀≥xₘ` and the editable distinction that at most one `y_i` can be zero.

After the endpoint refusal, withdraw `xₘ=1` and then withdraw `x₀=0`. Commit `y_r=0`. The previously verified evidence fixes `t=2r−1`; hence `x_(r−1)=1` and `z_r=x_r=0`. Every other `y_i` is `1`. This second choice uses the same visible cut coordinate and source proof.

## 7. Dynamic cut index and complete costs

The compiler also handles a broader recognized class: a verified chain `s₀≥…≥s_(h−1)` plus uniquely defined flags

\[
f=\beta\oplus[t=p],\qquad 1\le p<h.
\]

There are `K=h+1` cut positions. A state commitment forbids a prefix or suffix. A flag commitment forbids one position or the complement of one position. Each commitment therefore contributes at most two forbidden intervals.

The index retains, for every segment of a balanced interval tree, the minimum number of active exclusions, a pending range addition, and the number of positions attaining the minimum. A cut is feasible precisely when its exclusion count is zero. Insert or withdraw a commitment by adding or subtracting one on its at-most-two intervals. Standard interval decomposition visits `O(log K)` segments. Selected-value tests query whether the corresponding ranges have a zero-count position. First/last feasible cuts are found by descending the index; a full assignment is generated only when requested.

The independently checked source equivalence plus these interval operations proves correctness under arbitrary commitment replacement and withdrawal, including inconsistent combinations.

### Construction, evidence, and storage

After identifier indexing, local discovery has a constant bound per source node. Adjacent-pair discovery has a constant bound per edge: at most 256 source-row pairs are examined, union arity is four for eligible rewrites, and the projection/order/function candidates form a fixed finite set. A failed recognition attempt also costs `O(N)` and is charged before fallback. Incidence checks first reject variables with more than two incident nodes; they do not rescan an unbounded incidence list per candidate edge.

Independent local-equivalence checking enumerates at most sixteen assignments per accepted group. Source-group coverage and chain verification are linear. Thus source loading after reading the input, discovery, structural checking, initial DP, initial ruler indexing, and initial drawing all require `O(N)` source or scalar-record work. The entire input text must additionally be read; duplicated row text or long names is not free.

A complete static scene has `O(N)` variable incidences, source glyphs, proof references, edge labels, and cut marks. Full scene reconstruction costs `O(N)` marks plus label text. The application retains this scene across edits. Its selected-variable index queries cost `O(log N)`; its current-commitment list and excluded-cut display cost `O(c)` for `c` commitments. Consequently the actual viewer response has `O(log N+c)` indexed/display-record work on recognized inputs, plus the lengths of emitted names. It is not claimed to have logarithmic latency when it serializes a linear list.

The input, provenance and coordinate dictionaries require `B+O(N log N)` bits in a direct indexed encoding, where `B` is retained name/source text. A complete layout or serialized certificate adds its own output storage. Both approaches may retain the same source and discovered metadata.

For DP, feasibility masks require at most `32(N−1)` bits, since there are two directions and at most sixteen assignments per separator. Fixed row-witness slots require at most `128(N−1)` bits. On `F_m`, the exact mask allocation is `12m−4` bits, with `24m−8` bits for fixed two-bit row-witness slots. Local row marks, row projections and failure counts add `O(N)` logical payload bits; even with unbounded degree, `Σ_u log₂(deg(u)+1)=O(N)`. Node/variable indices, field framing and textual identifiers are additional.

For the cut index there are exactly `2K−1` active segment records. Minimum and lazy counts need `O(log |V|)` bits and multiplicities need `O(log K)` bits. The direct implementation therefore uses `O(N log N)` segment payload bits, plus commitments, flag parity bits, mapping/proof references and source/name storage. Its allocated Python array has extra unused slots. No total-memory saving is claimed.

The reported `logical_payload_bits` and cut value fields are **listed packed payloads**, not complete memory measurements. In particular, variable-length framing, some dictionary/index fields, proof serialization and Python heap overhead cannot be inferred from those totals. `verification.json` keeps the fields and qualifications separate.

A complete source audit costs `Θ(N)` on the exhibited family. A full witness has `|V|` output bits, in addition to names; a full DP certificate has linear record count. These costs do not become logarithmic because a cut index is also present.

## 8. Fair comparison and the attainable advantage

The family is `F_m`. The measured resources are table-bit inspections, scalar-mark inspections, changed records and listed retained-value bits. The competitors are:

- **Eager calibrated joint-table reader:** the supplied-tree DP in `engine.Solver`, storing every current directed joint separator mask and a source-row witness for each surviving assignment, reusing unaffected directions.
- **Certified cut reader:** `structure.CutIndex`, storing the exact source-derived coordinate mapping and a balanced interval index.

Both competitors are eligible for **the same** discovery, source proofs and cut preprocessing. The following changed-record theorem applies when the first competitor continues to materialize all current original-edge masks.

### Exact changed-message theorem

Start uncommitted and set `x₀=0`, owned by `O₁`.

For each of the `m` rightward edges `O_i→D_i`, the joint `(y_i,z_i)` mask changes from all four assignments to `{01,10}`: two feasibility bits change. For each of the `m−1` rightward edges `D_i→O_(i+1)`, the `x_i` mask changes from `{0,1}` to `{0}`: one bit changes. All leftward messages exclude the edited node and remain reusable.

Exactly **`2m−1` directed masks** and **`3m−1` feasibility bits** change. This already grants caching and reuse of unaffected messages. Source-row witness and support-count changes can add further changed records.

The cut reader changes a constant number of visible bound/commitment marks and `O(log m)` index records. The full ruler remains stored and source-audited; its creation was not free.

### Measured kernel counts

These counts are reproduced by `python verify.py`; they are not elapsed times. Each DP edit below reads four source-table bits; each cut edit reads zero. Loading, both preprocessing options, initialization, selected queries, storage fields and certificate checks are recorded separately in `verification.json`.

| `m` | Changed DP masks | Changed DP feasibility bits | DP mark inspections | DP changed records | Cut mark inspections | Cut changed records |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 2 | 57 | 7 | 52 | 5 |
| 4 | 7 | 11 | 282 | 28 | 75 | 9 |
| 16 | 31 | 47 | 1,182 | 112 | 111 | 13 |
| 64 | 127 | 191 | 4,782 | 448 | 147 | 17 |
| 256 | 511 | 767 | 19,182 | 1,792 | 183 | 21 |
| 1,024 | 2,047 | 3,071 | 76,782 | 7,168 | 219 | 25 |

A selected-domain query in already calibrated DP is constant in this bounded-arity model. The cut index uses logarithmic range queries. The gain concerns how the conditioned state is maintained and explained, not an across-the-board improvement in every operation.

### What a reader can reuse

A fresh source audit for the endpoint refusal must inspect information from every factor: an uninspected factor can undergo the single-row change proved in §6. This yields an `Ω(m)` cold-source lower bound. The cut reader pays it too.

After that audit, the endpoint refusal is the comparison of two incompatible cut bounds. A second choice reuses the same source equivalence. The visible justification reads a constant number of bound/coordinate marks, with `O(log m)` bits per index, rather than re-expanding the growing source chain.

This comparison is with an **expanded source-proof reader**. It is not a lower bound on a reader allowed to trust an already-verified current DP message. Such a reader can inspect a constant-sized message header as well. Nor is there an advantage over DP equipped with the same cut theorem. The structural gain is an exact reusable semantic coordinate system and fewer changed records relative to explicit original-edge materialization; it is available to either solver.

### Barrier to a stronger claim, and a usable matching construction

An unrestricted claim that table-derived diagrams beat DP with identical preprocessing cannot hold here. Run the same compiler alongside DP and retain the same `CutIndex`. The existing workbench already executes this construction: recognized cases use the index for edits; a fresh exact DP certificate is materialized on explicit request. This construction supplies the same `O(log m)` edit/query kernel and identical reusable evidence after `O(m)` preprocessing.

There is also a generic construction for any bounded-arity **factor path**, without recognizing the cut theorem. Let `L_i,R_i` be its left and right separators. Form a Boolean matrix `A_i` indexed by joint assignments on `L_i` and `R_i`; its entry is true iff some source row agrees with both assignments and the commitments owned at that factor. Its dimensions are at most sixteen by sixteen. Boolean matrix multiplication existentially matches the shared separator assignment. Running intersection gives the same induction as §4.

Store these matrices in a balanced product tree. A variable edit changes only its owner's matrix, then `O(log N)` constant-sized products. A selected bit is tested by restricting that matrix and composing the unchanged prefix and suffix products. Store a witnessing middle assignment for each true product entry to reconstruct a full assignment. This gives `O(N)` preprocessing and retained records, `O(log N)` edits and selected-bit tests, and linear full-witness expansion. It can generate a current original-edge message on demand by the corresponding prefix or suffix product. The exact Boolean product, finite dimensions and owner rule specify an implementable algorithm; the delivered cut-index/DP hybrid is an executable matching construction on `F_m`.

Thus the barrier comes with an attainable guarantee, rather than replacing the requested construction with a negative claim.

## 9. Transport, additional inputs, and verification

A bijection of variable identifiers transports assignments by composition with that bijection. A node renaming transports tree incidences. Reordering rows leaves relations unchanged; permuting columns together with their tuple coordinates preserves every assignment membership test. Join, projection, affine equations, implications, unique functional recovery and running intersection all commute with these transformations. Therefore every accepted source equivalence and every DP answer transports.

Layouts, witness choices and tied coordinate systems may change. Resource bounds depend on arity, node/edge/incidence counts and retained name lengths, not on the semantic content of names. Renaming a one-character identifier to a million-character identifier necessarily increases text I/O; the unchanged claim is the structural/table/mark bound, with actual label lengths charged.

The same builder is exercised on homogeneous order trees, homogeneous parity trees, the alternating mixed path, an order chain with parity flags, unrestricted four-variable relations, arbitrary small branching join trees, and empty tables. The homogeneous parity cases use exact parity glyphs plus joint-message inference; the compiler does not invent a cut coordinate when none has been verified.

Final reproducible verification is recorded in `verification.json` and `verification-tests.txt`:

- **22 unit tests pass**, with no failures, errors or skips.
- All **256 pairs of two-variable Boolean relations** on two overlapping bags are checked under **27 partial assignments** each.
- **80 random branching trees**, with eight subsequent edits each, are checked against exhaustive assignment enumeration; domains, selected-bit witnesses, full witnesses and certificates are checked.
- Tests exercise a **1,000-leaf star** and a path of **1,800 nodes**, including iterative traversal and reuse of unaffected messages.
- A guarded-incidence regression rejects a quadratic metadata implementation on a high-degree star.
- Bulk initialization is checked on **700 bags with 2,100 commitments**.
- Independent raw-table enumeration verifies the entire completion sets of `F₁,…,F₄`, not just selected witnesses.
- All **20 one-factor row additions** across those four families restore the endpoint pair and have independently checked witnesses.
- Identifier, node-order, row-order and consistent column transformations preserve the checked domains and counts.
- Certificate tampering is rejected, including missing messages, false status and invalid witnesses. Structural proof checking rejects invalid truth-set equivalences.

`verify.py` additionally regenerates the example files, writes source/certificate bundles, and reproduces the resource table through `F₁₀₂₄`. The live inspector's built-in inputs, HTTP load/edit/certificate routes, SVG XML, and JavaScript syntax were separately checked.

The linked `action_views`, `coherent_views`, and `compositional_synthesizer` directories were not retrievable during this work. No statement here relies on their contents or claims integration with those engines. The construction, proofs, inputs and checker are self-contained.

## 10. Requirement closure

| Requirement | Resolution |
|---|---|
| Every valid input, including inconsistent sources | Exact joint-separator recurrence and independent complete checker; explicit empty-table outcome |
| Select, commit, withdraw, determine existence and selected values | Executable inspector; exact cached DP or certified cut index |
| Discovery from tuple data without supplied roles | Exhaustive local fact tests and exact adjacent-pair projection/function tests |
| A feature retains meaning under coupling | Source equivalence and restriction/join proofs; no unchecked globalization of local actions |
| A source-level consequence before selection | Exact parity/order laws; the pair's cut distinction; `F_m` endpoint order and at-most-one zero flag |
| Evidence for refusal and reuse for a second choice | Source audit, complete DP certificate, reusable cut bounds and worked edits |
| Witness distinct from completions | Separate witness output; masks/verified cut set retain the possible-completion semantics |
| Unbounded mixed structural advantage | Every-factor-essential `F_m`; exact cut bijection; explicit changed-record theorem and reusable proof |
| Fair cached-DP comparison | Joint separators, per-state witnesses, unaffected-message reuse, equal preprocessing, and a matching hybrid construction |
| Loading, storage, inspection and update accounting | Separate analytical bounds and executable counters, with output/framing/identifier qualifications |
| Tuple-sensitive and transport tests | Required row modification, every-factor mutations, renamings and row/column permutations |
| Executable inputs, diagrams and independent results | Complete source package, local viewer, SVGs, test suite and certificate/verification files |

No unresolved mathematical or implementation obligation from the request is deferred to the user. The structural guarantee has the stated comparison scope; strengthening it to an unrestricted advantage over equally augmented DP is ruled out by the supplied matching construction.
