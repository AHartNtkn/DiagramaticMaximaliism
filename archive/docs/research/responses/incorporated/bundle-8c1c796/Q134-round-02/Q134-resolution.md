# Q134-request-02 resolved: diagrams, the same commitment, and a matching DP baseline

## 1. Result and deliverables

The construction is complete for the stated input contract. It discovers exact affine and order laws from allowed tuples, verifies useful compositions, and gives recognized relations an editable cut diagram. Every other valid input uses exact joint-separator tree dynamic programming. Empty tables produce an explicit contradiction. The application supports selection, commitment replacement, withdrawal, exact feasibility, selected-variable domains, separately labelled witnesses, and independently source-checkable evidence.

The growing mixed family is the alternating odd-parity/order path \(F_m\) in §6. The operation compared throughout is \(E_m\): load \(F_m\), commit \(x_0=0\), calibrate, and then **actually commit \(x_m=1\), retaining both commitments**. The second commitment makes the state inconsistent. A nondestructive probe of \(x_m\) is measured separately. The first endpoint edit is charged as setup and is not substituted for \(E_m\).

For that same operation:

- Every one of the \(2m\) source factors is essential to the refusal.
- Maintaining every current original-edge DP message changes exactly \(2m-1\) directed masks and \(3m-1\) feasibility bits.
- The certified cut index changes \(O(\log m)\) records.
- After a source audit, the refusal has a two-reason proof reusable for another choice.
- A delivered generic balanced matrix DP also performs \(E_m\) in \(O(\log m)\), without recognizing parity, order, or cuts. Thus the record advantage applies to explicit original-edge materialization; it is not an unrestricted advantage over equally preprocessed exact DP.
- Weakening or removing either required law changes this very refusal to acceptance. §9 gives completion counts, changed-message counts, explicit witnesses, and their proofs.

All comparison readers may use the same derived metadata and compact evidence; its construction and checking costs are charged. The report proves the claims, and the complete implementation reproduces the results.

| File | Purpose |
|---|---|
| engine.py | Contract validation, local relation discovery, cached joint-separator tree DP, source-row witnesses, independent complete certificate checker |
| structure.py | Exact local and adjacent-pair rewrites, independent global equivalence checker, cut coordinates, dynamic interval index |
| evidence.py | Immutable source-audited coordinates, proof finding, warm checking, independent cold checking, CLI |
| path_dp.py | Generic balanced Boolean matrix DP for factor paths, incremental edits, witnesses, independent complete certificate checker |
| adaptive_dp.py | Whole-contract comparison baseline: balanced DP on paths, exact tree DP otherwise |
| app.py, viewer.html, view.py | Working local inspector, discovered consequences, selected-bit evidence, source-derived diagrams |
| fixtures.py, matched_cases.py | Executable sources, independent counterfactual formulas and explicit witnesses |
| tests_engine.py, tests_structure.py, tests_path_dp.py, tests_evidence.py, tests_matched.py | 50 tests covering exactness, edits, proof integrity, source transformations and resource regressions |
| verify.py, matched_verify.py | Complete verification and the focused same-operation comparison |
| verification.json, matched-verification.json, verification-tests.txt | Machine-readable results, resource accounting and test output |
| certificates/*.json | Full DP certificates, compact cut proofs with source/model audits, and the reused second-choice proof |
| diagrams/*.svg, draw_matched.py | Supplied pair, changed pair, growing mixed examples, actual endpoint refusal and reuse |

The program requires Python 3.10 or later and uses the standard library. SVG generation also uses only the standard library; optional PNG previews use system Cairo/librsvg when available.

~~~bash
python verify.py
python evidence.py certificates/matched_cut_refusal.json
python evidence.py certificates/matched_second_choice.json
python adaptive_dp.py examples/matched_original.json --commit x0=0 --commit x4=1 --select x4
python app.py --port 8765
~~~

Open http://127.0.0.1:8765. Load a built-in source or a JSON input, select a variable, and commit 0, commit 1, or withdraw. Contradictory commitments remain stored until changed or withdrawn. The static source scene and audited coordinate theorem persist across edits. The display reports the current completion set through exact domains and, when recognized, feasible cuts; a requested witness is explicitly one assignment. Previously displayed exports and witnesses are marked stale after a revision.

For the discriminating pair:

~~~bash
python engine.py examples/pair.json --commit x=1 --commit w=1 --select x
python engine.py examples/pair_changed.json --commit x=1 --commit w=1 --select x
~~~

The first command reports infeasibility. The second supplies \((x,y,z,w)=(1,0,1,1)\).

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

The application uses bulk initialization when producing a source certificate from a cut-index state: it applies all current commitments before the two passes. Thus exporting after many edits costs `O(N)`, rather than replaying up to `|V|` linear updates. Witness extraction visits O(N) source/witness records; writing the assignment emits |V| bits plus identifiers. A complete certificate has O(N) records. If many factors name the same few variables, extraction need not be linear in the assignment output size alone.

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


### Executable evidence, with its preconditions charged

The source audit independently verifies every truth-set equivalence, source-group partition, consecutive chain edge and affine flag definition. It then creates a detached immutable coordinate dictionary. A variable record names its state position or flag position, affine right-hand side, numbered source group, cached source-node incidence count, and at most two source references. Warm proofs do not search the state order or traverse an unbounded incidence list. Replacing the source creates a new audited identity.

The audit also binds the source and model with a digest after reading their canonical encodings. This is a cache identity, not an assumption that an uninspected source hash proves a theorem. Cold verification reads and checks the actual supplied tables and model. Encoding, digest bytes and source rereads are reported.

The following are complete implemented operations in evidence.py:

- audit_ruler verifies the supplied source/model equivalence and returns the immutable coordinate cache.
- find_evidence derives constraints from all current commitments and an optional additional probe.
- check_evidence checks a dynamic proof against an already audited cache and an already validated commitment map.
- verify_evidence establishes those prerequisites from external source/model data and then checks the dynamic proof.
- verify_bundle additionally checks the selected-variable results exported by the inspector. The selected name, domain, and proofs for both bit values are mandatory together.

A probe is conjoined with the current commitments. It never replaces a conflicting existing commitment. The cold APIs validate every commitment name and bit before a negative proof may cite only a contradictory subset.

Let \(c\) be the number of current commitments. Each yields a lower bound, an upper bound, an excluded singleton, or a singleton equality expressed by two bounds. The finder intersects the bounds and records the excluded positions:

1. If the largest lower bound exceeds the smallest upper bound, export those two reasons.
2. If every integer between the bounds is explicitly excluded, export the consecutive excluded positions and their reasons.
3. Otherwise, export one allowed cut.

The search for an allowed cut skips only explicitly excluded positions. It does not scan the full source or all global cuts. Finding costs \(O(c)\) primitive inspections. Warm checking costs \(O(1)\) for a crossed-bound proof, \(O(k)\) for a cover of \(k\) positions, and \(O(c)\) for a positive cut, because the latter must satisfy every current commitment. A crossed-bound certificate reads two cited commitment records and bounded coordinate/provenance records. Indices occupy \(O(\log N)\) bits; the constant bound concerns scalar inspections, not a constant number of bits.

For \(E_m\) with the canonical coordinates, the proof is

\[
x_0=0\ \Rightarrow\ t\le0,\qquad
x_m=1\ \Rightarrow\ t\ge2m+1,\qquad
2m+1>0.
\]

The source audit supplies the equivalence between cuts and **all** completions. The two current literals supply the incompatible bounds. The same certificate is accepted unchanged for all three comparison readers.

For the implementation's tied \(m=1\) layout, \(x_0\) is a flag: its proof uses \(t=1\) and \(t\ge3\). For the measured \(m\ge2\) layouts, finding the proof inspects 23 scalar marks; checking it inspects 47 scalar marks and two reason records, with zero source-table bit inspections. The \(m=1\) counts are 25 and 49. These are warm costs after the charged immutable audit and commitment validation.

The compact dynamic JSON ranges from 653 to 680 UTF-8 bytes in the six measurements through \(m=1024\). This is not the size of a self-contained source export. The exported bundle also includes the source and audited model, so its cold output and checking costs are linear, plus name/index lengths. For the \(m=4\) raw-source CLI check, loading reads 96 table bits, source auditing reads 192 table bits, full commitment validation reads four scalar marks, and the dynamic proof reads 47 marks. The bundle also certifies both selected-bit answers; checking those two additional proofs reads 98 more marks, recorded separately. Source-audit scalar work is separately reported as 761 marks.

A full positive assignment emits |V| value bits plus identifiers even if one cut denotes it. The distinction between that assignment and all feasible cuts remains explicit.


## 8. Comparison for the very same retained commitment

### Family, readers and resources

The family is \(F_m\), with \(2m\) factors and \(3m+1\) variables. The resources are source-table bit inspections, scalar mark inspections, distinct affected records, retained value/index bits, proof finding/checking, and output size. No wall-clock ranking is claimed.

| Reader | Retained decision state | Eligibility for structural preprocessing |
|---|---|---|
| Eager calibrated joint-table DP | Every current directed original-edge joint mask, source-row witnesses, local filters and cached rejection counts | May retain and use the same audited cut theorem and evidence |
| Certified cut reader | Source-derived coordinates and balanced range-add index | Pays discovery, equivalence audit and index creation |
| Balanced joint-path DP | Boolean transfer matrices and balanced products, with source-row and middle-assignment witnesses | May retain the same metadata; its decision/update algorithm does not need it |

The balanced DP is executable in path_dp.py. The whole-contract baseline in adaptive_dp.py dispatches to it on paths and uses exact tree DP on other trees.

### Operation and measured state

Each reader executes this sequence on its own state:

1. Load the uncommitted source and build the charged caches.
2. Set \(x_0=0\) and finish all work required by that reader. This is setup.
3. Query the attainable values of \(x_m\) without editing. The answer is \(\{0\}\); the commitment map is unchanged.
4. **Set \(x_m=1\)** and retain \(C_1=\{x_0=0,x_m=1\}\). This is the measured edit \(E_m\).
5. Report no completion and an empty selected domain; find and check the evidence.

Steps 2–5 have separate counters. A refusal may be demonstrated by an attempted edit, but the implementation does not hide its propagation cost by silently rejecting that edit before it changes the retained state.

### Exact changed-message theorem

All directions below refer to the supplied path order. Before \(E_m\), the rightward masks already carry \(x_0=0\). The second endpoint commitment belongs to \(D_m\), so every rightward message excludes the edited owner and remains reusable.

For each \(i=1,\ldots,m\),

\[
M_{D_i\to O_i}:\quad
\{00,10,11\}\longrightarrow\{11\}
\]

on the joint separator \((y_i,z_i)\). Two feasibility bits change. For each \(i=1,\ldots,m-1\),

\[
M_{O_{i+1}\to D_i}:\quad
\{0,1\}\longrightarrow\{1\}
\]

on \(x_i\). One feasibility bit changes.

To see the propagation, \(x_m=1\) forces \((y_m,z_m)=(1,1)\) in \(D_m\); the odd equation then forces \(x_{m-1}=1\). Induct leftward. Before the second endpoint edit, the unconstrained right half admits exactly the three listed \((y_i,z_i)\) values and both \(x_i\) values. Thus exactly

\[
\boxed{2m-1\text{ directed masks},\qquad3m-1\text{ feasibility bits}}
\]

change. The unchanged rightward masks remain \(\{01,10\}\) and \(\{0\}\). Global inconsistency does not imply that every directed half-path message is empty: the opposite half-path requirements disagree.

Consequently, a reader required to materialize every current original-edge mask must modify \(\Omega(m)\) records for this exact edit. Cached witnesses and reuse of unaffected directions have already been granted. The cut reader performs \(O(\log m)\) index changes; its dynamic refusal reads two reasons. The balanced DP also performs \(O(\log m)\) record changes, as proved in §10.

### Reproduced kernel counts

Run python verify.py or python matched_verify.py. Each row measures step 4, not step 2. The eager and balanced edits each inspect four source-table bits; the cut edit inspects zero. Marks and affected records are distinct measurements.

| \(m\) | Changed eager masks | Changed feasibility bits | Eager marks | Eager affected records | Cut marks | Cut affected records | Balanced marks | Balanced affected records |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 2 | 45 | 7 | 39 | 5 | 26 | 3 |
| 4 | 7 | 11 | 261 | 28 | 57 | 7 | 54 | 5 |
| 16 | 31 | 47 | 1,125 | 112 | 93 | 11 | 80 | 7 |
| 64 | 127 | 191 | 4,581 | 448 | 129 | 15 | 106 | 9 |
| 256 | 511 | 767 | 18,405 | 1,792 | 165 | 19 | 132 | 11 |
| 1,024 | 2,047 | 3,071 | 73,701 | 7,168 | 201 | 23 | 158 | 13 |

The eager mark formula is \(72m-27\) and the affected-record count is \(7m\) for this implementation and edit. The latter includes changed commitment, local, rejection-count and message records; it is not the number of changed masks. Balanced product recomputations in these six cases are 1, 3, 5, 7, 9 and 11.

Post-edit feasibility costs eight further scalar marks for eager DP, three for the cut index and one for balanced DP. Selected-domain queries and common proof finding/checking are charged separately in the JSON. Adding those operations preserves the respective linear versus logarithmic update bounds.

For step 3, calibrated eager DP answers the selected-domain query in constant bounded-arity work: in the measured \(m=4\) case it inspects one source bit and eight marks. The cut and balanced implementations use logarithmic queries. There is no structural advantage claimed for that nondestructive probe.

### Loading, preprocessing and retained bits

For \(F_m\), the normalized source has \(8m\) rows and \(24m\) row bits. Graph validation, name indexing, local discovery, composition checking, initial inference, coordinate caching and scene construction are charged. Each has \(O(m)\) source/scalar work after reading identifiers; indexed addresses and actual strings add their bit/text costs. All readers are eligible for all of this metadata.

The JSON distinguishes local law discovery, ruler compilation, the compiler's check, the independent immutable evidence audit, each reader's initialization, the first endpoint setup, the probe, the second edit, status/domain queries and complete certificate generation/checking. The measured eager constructor repeats local discovery after the common discovery pass; its additional preprocessing is explicitly recorded as eager_constructor_local_discovery. Failed compiler attempts retain counters too. Application certificate/witness exports separately report any new bulk DP materialization, its local discovery, generation work and checking work. This prevents moving work from an edit into an unreported preparation phase.

For illustration, these are selected retained fields at \(m=1024\), with the same source available to every reader:

| Retained field | Bits or records | Scope |
|---|---:|---|
| Source row bits | 24,576 bits | Excludes identifiers and tree/index fields |
| Eager original-edge masks | 12,284 bits | \(12m-4\) bits |
| Eager fixed row-witness slots | 24,568 bits | \(24m-8\) bits |
| Eager listed logical payload | 141,286 bits | Source, masks, witnesses, projections, rejection counts, filters, commitments and local metadata; not total memory |
| Cut segment values | 151,663 bits in 4,099 records | Counts minima, lazy additions and minimum multiplicities |
| Cut commitment and coordinate-index fields | 6,146 and 36,876 bits | Source, proofs, identifiers and other indexes additional |
| Balanced leaf and product masks | 16,376 and 8,145 bits | Does not materialize every original-edge message |
| Balanced row and middle-assignment witness slots | 32,752 and 12,237 bits | Distinct witness roles |
| Balanced theoretical packed-state upper bound | 1,163,876 bits | Includes listed topology/index caches, framing and names; excludes optional common structural evidence and outputs |
| Common immutable evidence coordinates | 3,073 records | Index, kind, right-hand side, group, source references and incidence-count fields reported separately |

The balanced packed-state number is a specified encoding upper bound, not a serialization file size or a Python heap measurement. The eager/cut partial payloads must not be compared to it as complete memory totals. The audited model JSON at this size occupies 211,357 UTF-8 bytes in addition to its indexed coordinate cache and source tables. A source/model digest uses 256 retained bits, after its input has been read and checked. The detailed storage records state all reported inclusions and exclusions.

The overall direct implementations retain \(B+O(N\log N)\) bits including names, indexes and counters, where \(B\) accounts for source/name text and explicit serialized proof fields as appropriate. The mask payload alone can be linear in \(N\). No total-memory advantage is asserted.

## 9. Remove or weaken either structure: the same operation changes

“Remove a factor constraint” means replace its allowed relation by all eight triples while preserving the variable scope and the supplied tree. This keeps the input contract valid and imposes no condition at that node. It does not delete a node and thereby alter the incidence contract.

At location \(j\), set \(q=m-j\). Every row below recalibrates the modified source with \(x_0=0\), then actually sets \(x_m=1\). It is the same joint commitment and the same growing path, with the stated source change.

| Source modification | Completions after both endpoint commitments | Changed eager masks on second edit | Changed eager feasibility bits |
|---|---:|---:|---:|
| Original \(F_m\) | 0 | \(2m-1\) | \(3m-1\) |
| Add 011 to \(O_j\) | 1 | \(2q+1\) | \(3q+2\) |
| Add 101 to \(D_j\) | 1 | \(2q+1\) | \(3q+1\) |
| Replace \(O_j\) by the universal relation | 1 | \(2q+1\) | \(3q+2\) |
| Replace \(D_j\) by the universal relation | 2 | \(2q\) | \(3q\) |
| Replace every \(O_i\) by the universal relation | \(4^{m-1}\) | 1 | 2 |
| Replace every \(D_i\) by the universal relation | \(2\cdot4^{m-1}\) | 0 | 0 |

### Completion counts and witnesses

All unchanged pairs still impose \(x_{i-1}\ge z_i\ge x_i\). With the two endpoint bits fixed, the pairs before \(j\) force every earlier \(x\) and \(z\) to zero; pairs after \(j\) force every later \(x\) and \(z\) to one. The change at \(j\) must bridge \(x_{j-1}=0\) to \(x_j=1\).

For a parity weakening or removal, \(D_j\) forces \((y_j,z_j)=(1,1)\). Adding 011 to \(O_j\), or making it universal, permits exactly this bridge. Before \(j\), take \((y_i,z_i)=(1,0)\); after \(j\), take \((1,1)\). These choices give the unique complete assignment.

For the order weakening, \(O_j\) with \(x_{j-1}=0\) requires \(y_j\ne z_j\). The added D row 101 permits exactly \((y_j,z_j,x_j)=(1,0,1)\). A universal \(D_j\) permits both \((y_j,z_j)=(1,0)\) and \((0,1)\), giving two complete assignments. Every unchanged source row is satisfied.

If all parity constraints are removed, the remaining D triples have pairwise disjoint variable scopes. Each of the first \(m-1\) has four choices; \(x_m=1\) forces the last triple to 111; the independent \(x_0\) is fixed. Hence \(4^{m-1}\).

If all order constraints are removed, the remaining odd triples also have disjoint scopes. \(x_0=0\) leaves two choices in the first odd triple, each later triple has four, and the independent \(x_m\) is fixed. Hence \(2\cdot4^{m-1}\).

These constructions show that both kinds of law at every location participate in the original endpoint refusal. None of the growth is irrelevant padding.

### Where the changed-message wave stops

Every unchanged pair strictly to the right of \(j\) propagates exactly the original restrictions leftward. These \(q\) pairs contribute two changed masks and three changed bits each.

At a weakened or universal \(O_j\), the final \(D_j\to O_j\) mask still changes from \(\{00,10,11\}\) to \(\{11\}\), contributing one mask and two bits. The changed parity relation can now support both values of \(x_{j-1}\), so propagation stops.

At \(D_j\) with added 101, the pre-edit projection is still \(\{00,10,11\}\); the post-edit projection is \(\{10,11\}\). That contributes one changed mask and one bit. The odd relation then supports both \(x_{j-1}\) values.

At universal \(D_j\), either value of \(x_j\) has every joint \((y_j,z_j)\) assignment as support. Its leftward mask does not change; propagation stops before that boundary. Cached witness rows may nevertheless change. The table counts feasibility masks/bits separately from all affected records.

If all O factors are universal, only the last D-to-O mask changes. If all D factors are universal, no directed feasibility mask changes. Local filters and witness records are still separately accounted.

### Evidence after the change

The old exact cut equivalence fails on every listed modification and the source checker rejects it. In the local bridge, adding 011 to O breaks \(x_{j-1}\ge z_j\); adding 101 to D breaks \(z_j\ge x_j\). Therefore the former endpoint bound contradiction cannot be reused as evidence about the modified source.

The builder reruns discovery and checks any proposed new depiction; exact DP remains available. The correct endpoint result is now acceptance, supported by the explicit assignments above or the solvers' independently checked source witnesses. Producing and checking a full assignment costs \(\Theta(m)\) records and at least its \(3m+1\) bit output. That cost applies to every reader choosing this complete witness format.

Balanced DP still takes \(O(\log m)\) for the actual edit on these paths without requiring either structure. Eager propagation is limited by the formulas in the table. Reusing the original two-bound refusal would be wrong; the supplied mutation tests reject precisely that reuse.

### Cold-source lower bound for the same endpoint refusal

The source audit cost cannot be eliminated by merely rephrasing the diagram. For each \(j\), consider a one-bit source change with the same row count, node scopes, row positions and text lengths:

- In \(O_j\), replace the existing row 001 by 011.
- In \(D_j\), replace the existing row 100 by 101.

The explicit bridge assignments above use the new row and do not need the removed row. Thus either single-bit replacement makes the same endpoint pair compatible. There are \(2m\) distinct sensitive row bits in the original input.

Suppose a fresh exact checker of endpoint infeasibility inspects fewer than those \(2m\) designated bits and has no trusted previous source audit. Change one uninspected sensitive bit. Every inspected bit and header remains identical, but the correct answer changes. The checker therefore cannot be exact on both inputs. An exact cold raw-source checker needs \(\Omega(m)\) source-bit inspections for this operation on this family.

A trusted immutable summary of a previously audited source changes the premise and permits the warm constant-reason proof. Both DP and diagram readers may use that same summary. A stored hash does not remove the cost of establishing it from raw input.

## 10. The barrier concerns \(E_m\) on \(F_m\), and has executable scope

The proved structural advantage is against a specified storage policy: materializing all current directed original-edge masks. It is not a lower bound for every exact DP organization, and it does not establish a strict warm-evidence advantage against a reader allowed to trust an already checked current message.

There are two matching constructions on the very same family and operation:

1. Give a DP reader the same verified cut metadata and interval index. The main application executes this hybrid and materializes complete generic DP evidence when requested.
2. Use the generic balanced joint-separator construction below, without interpreting the source laws. This is implemented and measured, not left as pseudocode.

### Generic balanced transfer matrices

For a factor path \(u_1,\ldots,u_N\), let \(L_i\) and \(R_i\) be the variable sets at its left and right separators; the outer separators are empty. Form the Boolean matrix

\[
A_i(\ell,r)=
\bigvee_{\substack{a\in R_{u_i}\\
a|_{L_i}=\ell,\ a|_{R_i}=r}} C_{u_i}(a).
\]

The row index \(\ell\) and column index \(r\) are complete joint assignments. If the separators overlap, inconsistent boundary assignments have a false entry. Each dimension is at most \(2^4=16\). A true entry stores a witnessing source-row index.

For adjacent path intervals, compose by Boolean matrix multiplication:

\[
(A B)(\ell,r)=
\bigvee_s A(\ell,s)\land B(s,r),
\]

where \(s\) is an assignment on their entire common separator. A true product entry stores a witnessing \(s\). Running intersection ensures that variables named on both sides of the split also belong to this separator. Thus compatible interval assignments agree on every common variable, and Boolean composition records exactly the extendible boundary assignments.

Store the leaf matrices and products in a balanced binary interval tree, with exactly \(2N-1\) records and height \(\lceil\log_2N\rceil\). Its root has one entry because both outer boundaries are empty. That entry is true exactly when a completion exists.

A commitment is applied at its variable's fixed source owner. An edit rebuilds that one bounded-size leaf matrix, then at most one matrix per ancestor. This costs \(O(1+\log N)\) source/mark inspections and affected records. Initialization is \(O(N)\). A domain query substitutes a temporary owned-bit restriction and recomposes its ancestor path, without mutating commitments, for each of the two bits. It also costs \(O(1+\log N)\).

When only a leaf witness changes and its mask stays equal, propagation may stop: ancestor witnesses name middle-separator assignments, and later witness expansion reads the current descendant records. No stale copied full assignment is trusted.

A full witness descends the product witnesses and chosen source rows, taking \(O(N)\) records plus name/output size. A complete independent checker verifies every leaf entry against its source rows, every product entry against full Boolean composition, both zero and one entries, the balanced interval partition, the commitment map, and the root claim. Witness checks alone would not certify a false root.

This gives an attainable matching bound for \(E_m\) on \(F_m\), which is a path with \(N=2m\). It also handles arbitrary bounded-arity factor paths under the input contract. For branching trees, adaptive_dp.py dispatches to the exact cached tree solver in §4. The resulting baseline is usable on every valid input: \(O(N)\) initialization; \(O(\log N)\) path edits; \(O(N)\) worst-case branching-tree edits; exact selected domains and independently checked evidence throughout.

### What the reusable drawing adds

After a paid source audit, the cut proof makes the relationship between endpoint commitments and later flag choices explicit. Its two-bound refusal avoids repeatedly expanding all local source equivalences. The smaller visible proof is compared with an expanded source-chain justification, whose size is linear.

An already validated DP status mark can also be inspected in constant time. A DP reader equipped with the same audited coordinate dictionary can display the identical two-reason proof and reuse it for the same second choice. The semantic coordinate system is a source-derived result available to either inference implementation.

## 11. Transport, complete verification and scope

A bijection of variable identifiers transports assignments by composition with that bijection. Node renaming transports tree incidences. Row reordering preserves relation membership. A consistent column permutation permutes each row in the same way as its variable list. Join, projection, affine equality, implication, unique functional recovery and running intersection commute with those transformations. Every checked equivalence, full completion set, DP domain and witness therefore transports.

Layouts, witness choices and tied cut ordinals may differ. Structural resource bounds depend on arities, source/incidence counts and address widths. Text costs depend on actual identifier lengths; replacing a one-character name by a million-character name is not free input/output.

The same builder runs on homogeneous order and parity trees, the alternating mixed family, an order chain with affine flags, unrestricted four-variable relations, branching join trees, and empty tables. A homogeneous parity source receives verified parity equations and generic joint-message inference; it is not assigned an unverified cut axis.

The reproducible results are in verification.json and verification-tests.txt:

- **50 unit tests pass**, with no failures, errors or skips.
- Every pair of two-variable relations on two overlapping scopes is tested: 256 relation pairs, with 27 partial assignments per pair.
- 80 random branching trees receive eight subsequent edits each and are checked against raw assignment enumeration, including selected values, witnesses and certificates.
- A 1,000-leaf star and a path of 1,800 nodes test arbitrary degree/depth and unaffected-message reuse.
- A guarded incidence-list regression detects a quadratic structural discovery pass on a high-degree star.
- Bulk initialization is checked on 700 source nodes with 2,100 commitments.
- Independent raw-table enumeration verifies the complete solution sets of \(F_1,\ldots,F_4\).
- The 52 matched original/weakening/removal cases through \(m=4\) verify endpoint completion counts, changed masks, changed bits, explicit witnesses and rejection of obsolete cut proofs.
- The 20 same-row-count one-bit adversaries through \(m=4\) verify the cold-source lower-bound construction.
- Balanced-path tests cover four-variable joint separators, interior commitment owners, empty separators/tables, withdrawal, exact full certificates and witness-only changes.
- Evidence tests cover crossed bounds, explicit excluded-position covers, positive-proof completeness, source/model/provenance tampering, invalid uncited commitments, missing selected-bit proofs, immutable snapshots, key-order-independent binding, and guarded warm checks at \(m=2048\).
- Identifier, node-order, row-order and consistent column transformations preserve domains and denoted completion sets. Proof and certificate tampering is rejected.

The full verification command regenerates inputs and evidence bundles, checks all three readers and common compact evidence, and reproduces the matched resource table through \(F_{1024}\). The focused command writes matched-verification.json with the same operation, counterfactuals and exported examples. Both commands are complete; neither requires filling in code.

The live inspector was also exercised through local HTTP: source loading, the first endpoint commitment, the actual second commitment, compact export, an additional nondestructive probe, complete DP export, absence of a witness under contradiction, and withdrawal. SVG XML and JavaScript syntax were checked. The two focused diagrams are regenerated by python draw_matched.py from actual audited states.

The linked action_views, coherent_views and compositional_synthesizer directories were not retrievable during this work. No claim depends on their contents or asserts integration with them. The supplied construction, proofs, executable sources and checkers are self-contained.

## 12. Requirement closure

| Requirement | Resolution |
|---|---|
| Correct result for every valid tree, including inconsistent sources | Exact joint-separator recurrence; empty-table handling; complete independent certificate checker |
| Selection, commitment, withdrawal, feasibility and selected values | Working inspector and exact indexed/DP APIs; contradictions retained |
| Discovery from tuples without supplied interpretations or selectors | Exhaustive local tests and exact adjacent-pair projection/function tests; failed recognition selects exact fallback |
| Meaning survives coupling | Verified truth-set equivalence, join/projection and running-intersection proofs; local symmetries are not promoted unchecked |
| Source consequence before selection | Local equations/implications, exact cut maps, endpoint order and distinct flag positions |
| Joint refusal depends on heterogeneous laws | \(E_m\) on \(F_m\), with every factor essential by explicit bridge witnesses |
| Scaling is for the very same operation | Calibrate \(x_0=0\), then retain \(x_m=1\); exact leftward changed-mask theorem and measured second edit |
| Change when either structure is weakened or removed | Seven-row counterfactual table, complete assignment formulas, propagation-stop proof and rejection of obsolete evidence |
| Barrier uses the same operation and family | Executable balanced joint-path DP matches \(O(\log m)\) for \(E_m\) on \(F_m\) |
| Barrier supplies a whole-contract usable construction | Adaptive dispatch to balanced paths or exact generic tree DP |
| Independently source-checkable refusal and second choice | Cold audit, compact crossed-bound proof, complete DP certificates, immutable theorem reused at a flag cut |
| Witness distinct from all possibilities | Separate witness output; exact cut set and joint support masks preserve all-completion semantics |
| Fair caching, witnesses, reuse and preprocessing | All explicitly allowed; common metadata/evidence charged and offered to every reader |
| Loading, retained bits, inspections, updates and evidence | Separate phase counters, exact mask/bit theorem, payload/index/output qualifications and cold lower bound |
| Transport and tuple sensitivity | Renaming/permutation proofs and executable tests; prescribed changed tuple produces the prescribed witness |
| Inputs, diagrams and independently checkable results | Full runnable package, live inspector, SVG/PNG diagrams, certificates, 50 tests and machine-readable measurements |

Every requested construction, comparison, counterfactual and checking obligation has a concrete result above. The advantage is stated for its proved reader/resource scope; the stronger unrestricted DP advantage is closed by the executable matching construction.
