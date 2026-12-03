# Q135-request-02 resolved: independent drawings, paid updates, and reusable evidence

**Disposition.** The remaining design decision is resolved under the specified binary-cell observation contract. There is a matching update/probe trade-off on the growing diagonal-plus-successor family, a compact-footprint obstruction when both rows have at most one run, and a charged public-relation representation that changes loading and update costs on exactly the same relation.

The principal conclusions are:

1. **Updates and reuse have a matching trade-off.** For \(n=2m\), with the right row \(B_*=\{2,4,\ldots,2m\}\) completely learned, let \(u\) bound the number of left drawing cells changed by one membership edit and \(q\) be the worst new-probe count. Every exact independent canonical encoding satisfies
   \[
   m+1\le\sum_{j=0}^{\min(u,q)}\binom qj.
   \]
   A tunable OR hierarchy attains the resulting order: \(O(h)\) local update work and \(O(hn^{1/h})\) new probes, with \(O(n)\) drawing and updater-index bits. Section 5 proves the lower bound for all encodings and the matching construction.

2. **Learning a singleton partner changes the compact-code comparison.** If a left drawing has \(M\) binary addresses, the warm one-run workload satisfies
   \[
   m\le2^q\binom Mq.
   \]
   Therefore \(M=O(\log n)\) forces \(\Omega(\log n)\) worst-case warm probes, even with the right singleton fully known. A bitmap uses at most two. Changing that partner to a long interval, still within the one-run class, makes the bitmap require \(\Theta(n)\) worst-case new probes, while the binary hierarchy and compact run code need \(O(\log n)\).

3. **The public relation should be represented according to its structure.** At \(n=256\), the implemented formats use 65,579 public bits for a dense matrix, 43 for the exact successor descriptor, and 75 for that descriptor plus one arbitrary exceptional edge. All formats receive and validate the same explicit table. For the identical successor relation, sparse enumeration supports linear right-row loading and logarithmic binary-hierarchy updates; the implemented dense enumeration requires quadratic loading and linear relation scans per right update.

The accompanying `Q135-replay-02.zip` supplies complete loaders, readers, local updates, compatibility edits, a common input driver, rendered grids, transcripts, benchmarks, and independent checkers. The proofs are self-contained. Finite tests establish implementation results, not the asymptotic theorems.

## 1. Task and accounting boundary

Let \(A,B\subseteq[n]\) and public \(R\subseteq[n]\times[n]\). The required witness set is
\[
W_R(A,B)=\{(a,b):a\in A,\ b\in B,\ R(a,b)=1\}.
\]
Left and right names have distinct roles even when their numeric labels agree.

The compiler receives only \(R\) and public layout parameters. Each loader receives the convention, its side, and its own raw membership row. The common driver accepts the same `relation`, `left`, and `right` fields for the bitmap, edge, binary-tree, run-code, rectangle, and new fanout layouts. A public `k` promise is needed only by compact run encoding; the other layouts are valid on every row.

The reader receives only the convention, a two-bit cell-probe function, and previously earned observations whose marks remain valid. It receives no raw input row, private updater count, proposed witness, changed membership coordinate, or catalogue identifier. Saved `sources`, `source_relation`, and transition records are audit inputs, never reader arguments. `ProbeDevice` captures only the physical grids.

The lower bounds concern deterministic exact readers and genuine loader outputs. An unchanged partner may already be known completely, but its acquisition remains a paid earlier cost. Initial reader state must be independent of a newly replaced unknown row.

### 1.1 Charges kept separate

| Quantity | Unit and treatment |
|---|---|
| Public preprocessing | Explicit relation entries, construction operations, temporary memory, retained relation/addressing indexes |
| Loading or full replacement | Raw source bits, validation/construction work, initialized drawing/index state |
| Membership edit | Drawing changes, private-index operations and changes, diagnostic changes, optional snapshot/audit work |
| Drawing storage | Occupied bits and all addressable cells, including header, padding, and registration |
| Reading | New paired-cell probes, retained observations, derived indexes, workspace, computation |
| Output | A result tag and two names for a witness; transcript/rendering bytes separately |

A word operation is not a drawing probe. The word model has words large enough for a name or count, with constant-cost Boolean operations, shifts, comparisons, and ordinary bounded-word arithmetic. The symbolic bitset implementation additionally declares count-trailing-zeros. A witness takes two name words, or \(2\lceil\log_2n\rceil\) name bits for \(n\ge2\), plus a result tag.

Packed capacities, named operation counters, CPython allocation measurements, JSON bytes, and rendered pixels are distinct units. A read of a retained working copy is computation, not fresh access to the external source. For the successor family on unrestricted rows, or a run class with \(k\ge1\), every exact raw loader must in the worst case inspect all \(n\) source positions: an unread zero could be the sole selected name, distinguishable by a compatible partner.

### 1.2 Retained source-dependent state is explicit

For one new fanout layer, let \(D\) be data cells, \(F\) the full grid, and \(S\) private Gray-counter/parity capacity. The implementation retains the \(F\)-bit grid, a charged \(D\)-bit payload mirror, the \(S\)-bit updater index, and three row-dependent occupancy counters. Those counters cost
\[
K=\operatorname{bitlength}(D)+\operatorname{bitlength}(F)+\operatorname{bitlength}(S),
\]
with zero width for the constant private-occupancy count when \(S=0\). Its reported retained source-dependent capacity and packed layer serialization are therefore
\[
D+F+S+K.
\]
The updater index is absent from the probe interface. A probe snapshot adds another \(F\) bits per side. Exact public-convention JSON bytes and CPython bytes are reported separately.

For \(z\) earned address/value records across both sides, the cache serialization costs
\[
2\operatorname{bitlength}(D)+
z\bigl(\max(1,\lceil\log_2D\rceil)+1\bigr).
\]
The first term encodes each side's record count. A warm derived index adds
\[
n+T+\operatorname{bitlength}(n)+
\ell\max(1,\lceil\log_2n\rceil),\qquad0\le\ell\le2,
\]
for the original right row, transformed OR summaries, candidate count, and optional at-most-two candidate names. Derived summaries are not inserted into the observation cache as free probes.

Per-operation search-stack capacity is recorded. Diagnostic work dictionaries and copied transcript caches are audit output; actual Python/JSON sizes are recorded. Legacy-layout baselines report complete serialized scenes, public indexes, payload mirrors, probe snapshots, and derived candidate lists. A physical-footprint column does not claim to measure total host RAM.

These quantities are implemented in `q135_dynamic.py` and independently reconstructed by `independent_dynamic_check.py`. Scene records expose `metrics`, `load_work`, `artifact_costs`, and operation `work`.

## 2. Choose and inspect the public relation quantitatively

Define
\[
R_0(a,b)\iff b=a\text{ or }b=a+1\le n,\qquad
E=R\triangle R_0,\qquad e=|E|,\qquad N=n^2.
\]
The compiler reads the explicit table and creates one of two exact public formats.

**Successor-XOR:** store exceptional pair keys in sorted row-major order and sorted column-major order. Return the base formula XOR exception membership. The column index is paid and supports incoming-neighbor enumeration. This format retains no original matrix.

**Dense:** store the complete row-major matrix in packed words, with zero high padding. No adjacency index is silently supplied.

Let
\[
L=\max(1,\lceil\log_2N\rceil),\quad
w=\max(64,\operatorname{bitlength}(N+1)),
\]
and let the paid header size be
\[
h_R=9+2\operatorname{bitlength}(n)-1+\operatorname{bitlength}(N).
\]
It records version, mode, self-delimiting dimension, and exception count. Exact implemented sizes are
\[
S_{\rm sparse}=h_R+2eL,\qquad
S_{\rm dense}=h_R+w\lceil N/w\rceil.
\]
`auto` chooses the smaller payload. Forced formats expose their differences on the same \(R\).

| \(n\) | Pure successor, sparse | One far exception, sparse | Dense |
|---:|---:|---:|---:|
| 16 | 27 bits | 43 bits | 283 bits |
| 64 | 35 bits | 59 bits | 4,131 bits |
| 256 | 43 bits | 75 bits | 65,579 bits |

These numbers follow from the formulas and are reproduced by `relation_store.py`.

### 2.1 Storage and computation are separate decisions

Let \(e_a,e^b\) be exception counts in a row and column.

| Operation | Successor-XOR implementation | Dense implementation |
|---|---|---|
| \(R(a,b)\) | \(O(1+\log(e+1))\) comparisons | One addressed packed-bit lookup |
| Enumerate a row | \(O(1+\log(e+1)+e_a)\) | \(n\) candidate tests |
| Enumerate a column | \(O(1+\log(e+1)+e^b)\) | \(n\) candidate tests |
| All transformed right memberships | \(O(n\log(e+1)+n+e)\) | \(n^2\) candidate tests |
| Public edit, excluding immutable copy | Sorted-array shifts, \(O(e+1)\) worst case | One packed-word change |

Sparse enumeration merges the surviving at-most-two base neighbors with sorted exceptions. Calling it separately for every row incurs the displayed \(n\log(e+1)\) term; an unimplemented bulk sweep is not credited.

Every initial compilation reads exactly \(n^2\) supplied entries. Even recognizing the formula requires inspecting them: an unread entry could be an exception. The compiler temporarily packs the table and, when needed, sorts column keys. Temporary allocations and comparisons are reported. Compression does not erase initial source inspection.

Immutable edits additionally copy the stored arrays. A requested format switch executes \(n^2\) reconstruction tests through the old code and pays those lookups. A sparse-to-dense switch is therefore not claimed to have \(O(n^2)\) scalar time independently of \(e\); lookup comparisons can add a \(\log(e+1)\) factor.

A lossless public description of the family with exactly \(e\) exceptions must distinguish \(\binom{n^2}{e}\) choices, requiring at least
\[
\log_2\binom{n^2}{e}
\]
bits. For fixed positive \(e\), the implemented \(O(e\log n)\) space is optimal in order. This is a bound on lossless public relation descriptions, not a prohibition on moving paid information into another declared data structure.

### 2.2 Identical compatibility, different update work

For pure successor compatibility, sparse enumeration returns at most two incoming and two outgoing neighbors. The hierarchy below then supports \(O(h)\) local updates on either side.

Force the same table into the implemented dense format. An interior right edit scans \(n\) incoming candidates and two complete outgoing rows: exactly \(3n\) candidate tests in the measured height-one case. Its relation work is \(\Theta(n)\), although its changed drawing marks are unchanged.

This comparison is reproduced by `verify_dynamic_bounds.py`. A dense implementation could build adjacency or bitset indexes, with their storage, construction, and update costs explicitly added.

## 3. Drawing and inspection rules

Choose public \(1\le h\le\lceil\log_2n\rceil\) for \(n\ge2\), and \(h=1\) for \(n=1\). Set
\[
b=\max(2,\lceil n^{1/h}\rceil),\qquad
H=\min\{t\ge1:b^t\ge n\}\le h.
\]
The executable computes \(b\) with integer comparisons.

### 3.1 Placement derived from compatibility

For levels \(t=0,\ldots,H-1\), partition \([n]\) into consecutive intervals of length \(b^t\), shortening the final interval. Concatenate levels in increasing order. There are
\[
T=\sum_{t=0}^{H-1}\lceil n/b^t\rceil
\]
tree addresses. Omit the single global root. Do not allocate a fully padded \(b^h\)-leaf tree; that padding need not be a constant multiple of \(n\).

For interval \(I\), paint
\[
L_I(A)=[A\cap I\ne\varnothing],\qquad
U_I(B)=[C_R(B)\cap I\ne\varnothing],
\]
where
\[
C_R(B)=\{a:\exists b\in B,\ R(a,b)=1\}.
\]
Level-zero left bits are actual memberships; right bits are transformed memberships. Append \(n\) cells for the original right row, with constant zeros on the left. Thus
\[
D=T+n,\qquad T\le2n+H=O(n).
\]
Each layer is prepared independently.

For successor compatibility, \([C_R(B)]_i=B_i\lor B_{i+1}\), with \(B_{n+1}=0\). Numeric overlap is unnecessary. A transformed hit does not identify which right neighbor supports it, which is why original-right selector marks remain present.

### 3.2 Finite grid, labels, and registration

Let
\[
w_G=\max(1,\operatorname{bitlength}(\max(n,D,5,h))),\qquad g=4w_G+1.
\]
The header stores \(n,D\), layout identifier 5, requested height \(h\), and side. Arrange header and data in a row-major interior with
\[
C=\lceil\sqrt{D+g}\rceil,\qquad L_G=\lceil(D+g)/C\rceil.
\]
Pad unused interior cells with zero and add a one-cell frame of ones. The exact footprint is
\[
F=(C+2)(L_G+2).
\]
Every data address translates to a physical grid position before a probe is answered. There is one finite page per layer. Occupancy counts include header and frame.

SVGs show three charged copies: left, right, and paired occupancy. Captions, probe lists, and cache summaries are output annotations outside the raw grids, never extra loader marks or input observations.

### 3.3 Named verification

Evaluate public \(R(a,b)\). If false, reject without a drawing probe. Otherwise read the left singleton for \(a\); if selected, read the original-right mark for \(b\). At most two paired-cell probes establish the answer. Every positive result binds these original membership marks.

### 3.4 Located search and negative certificates

Visit top-level intervals in order. Discard an interval if either observed OR is zero. If both are one, visit its children. At an agreeing singleton \(a\), inspect original-right marks among its public neighbors until finding \(b\), and return \((a,b)\).

**Positive correctness.** The left singleton establishes \(a\in A\), the original-right mark establishes \(b\in B\), and public \(R(a,b)\) establishes compatibility. A positive transformed singleton guarantees successful neighbor selection.

**Negative correctness.** An unsuccessful search has a frontier of discarded intervals partitioning \([n]\). Any proposed pair's left name belongs to one such interval. A zero left summary excludes its left membership; a zero right summary excludes every selected right neighbor of every left name in that interval. Hence the observations exclude every witness.

This is a fallback for every explicit Boolean relation. Complete tree traversal and at most one right-selector scan cost at most \(T+n=O(n)\) new probes. Relation computation is separately priced. For successor compatibility, selection tests at most two right names.

The rendered scenes include distinct off-diagonal witnesses \((6,7)\), \((4,5)\), and \((7,8)\), disjoint long runs, and exact negatives.

### 3.5 Acquired evidence and replacement

`acquire_right` observes every original-right strip cell, paying each missing probe. Only then does `prepare_warm` derive transformed support and OR summaries from earned observations plus public \(R\).

After left replacement, right observations and their derived index remain valid; left observations are discarded. After right replacement, left marks and observations remain valid, while the old right observations and warm index are discarded. Both directions have checked scenes.

The replay charges cache copies for separate reader snapshots. The production `reuse_right` method can retain the unchanged cache and derived index by reference. If successive readers add observations to that cache, subsequent provenance must name an operation that actually earned them; an earlier snapshot cannot justify later observations.

When transformed support has at most two candidates, the warm reader directly probes their left leaves. Otherwise it searches the hierarchy, skipping intervals whose right zeros follow from acquired raw-right evidence. Derived summaries are computed evidence, not free extra observations.

## 4. Updates, full replacements, and compatibility edits

### 4.1 Paid counts make deletion local

Every non-leaf interval retains its selected-leaf count. A level-\(t\) count uses \(\operatorname{bitlength}(\min(n,b^t))\) bits plus one parity bit. The shortened final interval uses the same charged width as its level. Exact private capacity is
\[
S=\sum_{t=1}^{H-1}\lceil n/b^t\rceil
\bigl(\operatorname{bitlength}(\min(n,b^t))+1\bigr).
\]

Store count \(c\) as \(g=c\mathbin{\mathrm{xor}}(c\gg1)\), with \(p=c\bmod2\). A valid increment uses mask 1 if \(p=0\), otherwise \(2(g\mathbin{\&}(-g))\). A valid decrement uses mask 1 if \(p=1\), otherwise \(2(g\mathbin{\&}(-g))\); decrementing zero is rejected. XOR the mask into \(g\), then toggle \(p\). Exactly one Gray bit and one parity bit change. The OR is zero exactly when \(g=0\).

The least-set-bit expression needs a constant number of declared word operations. Each packed count spans at most a constant number of words. Complete chunks contribute at most
\[
n\sum_{t\ge1}\frac{t\log_2b+2}{b^t}=O(n)
\]
bits uniformly for \(b\ge2\). At most one shortened chunk per level adds \(O((\log n)^2)=O(n)\) bits. Thus \(S=O(n)\). Actual Python allocations are measured separately from this packed capacity.

### 4.2 Local-update guarantees

| Change | Changed drawing cells | Counter steps | Work with sparse pure-successor \(R\) |
|---|---:|---:|---:|
| Left membership | At most \(H\) | Exactly \(H-1\) | \(O(H)\) word operations |
| Right membership | At most \(2H+1\) | At most \(2(H-1)\) | \(O(H)\) word operations |
| Compatibility entry | At most \(H\), on the right | At most \(H-1\) | Path repair plus paid public edit/enumeration |

Every count step writes two Gray/parity bits. An ancestor can be stepped twice when two transformed leaves change, so total writes and net Hamming changes are separate. Binary occupancy diagnostics can change \(\Theta(\log n)\) bits despite \(O(H)\) word work; those changes are separately recorded.

The genuine local path is `flip(..., in_place=True, audit=False)`. It performs no whole-layer copy or scan. The default snapshot-preserving audited call additionally pays \(\Theta(D+F+S+K)=\Theta(n)\) extent. Its total cost is not reported as logarithmic.

For arbitrary \(R\), a right edit can affect every incoming neighbor, and repair may scan every outgoing neighbor of those names. The general fallback pays this degree-dependent work. The \(O(H)\) right-update guarantee is specific to sparse successor compatibility.

### 4.3 Whole replacement

A new raw row costs \(n\) source reads. Bottom-up construction sums preceding-level counts in \(O(T)\) additions instead of rescanning leaves at every level. Sparse successor loading takes \(O(n)\) work; dense enumeration can add \(n^2\) right-side relation tests.

The other drawing remains exactly reusable. Observations of a replaced drawing are invalidated even when an audit reveals a small difference.

### 4.4 Compatibility edit and retained evidence

Changing \(R(u,v)\) can alter only transformed-right coordinate \(u\). Repair that singleton and its ancestors. Every left mark and every original-right mark remains valid.

For \(A=\{1\},B=\{n\}\), successor compatibility is negative for \(n>2\). Adding \((1,n)\) creates that unique far-edge witness; deleting it restores the negative. The replay performs both edits in both public formats, then reruns unused rows. Fresh \(\{2\}\) remains negative and \(\{n-1\}\) produces the different witness \((n-1,n)\).

After a relation edit, the replay conservatively retains only acquired original-right strip evidence and recomputes its paid warm index. It does not reuse stale transformed observations. A completely acquired right row requires no new right probes. More selective reuse of unaffected tree marks is possible but unnecessary for the bounds.

## 5. Matching warm update/probe trade-off on one nonidentity family

Fix \(n=2m\), \(R=R_0\), and
\[
B_*=\{2,4,\ldots,2m\},\qquad
\mathcal A=\{\varnothing,\{1\},\{3\},\ldots,\{2m-1\}\}.
\]
Every left/right pair of numeric-name sets is disjoint. The empty row is negative; left row \(\{2i-1\}\) has unique witness \((2i-1,2i)\). There are \(m\) relevant off-diagonal pairs, growing with \(n\).

Let \(f(A)\) be any canonical independent left drawing, and define
\[
u=\max_{A,i}d_H(f(A),f(A\triangle\{i\})),
\]
over legal edits. Let \(q\) be the worst new-probe count on \(\mathcal A\), after arbitrary initial state independent of the new \(A\), including complete knowledge of \(B_*\).

### Theorem 1: sparse observation bound

\[
\boxed{m+1\le\sum_{j=0}^{\min(u,q)}\binom qj.}
\]

**Proof.** Remove repeated address probes along an execution using reader memory. All right responses are fixed. At an adaptively selected address \(a\), normalize the left response by XOR with the baseline bit \(f(\varnothing)_a\). This relabels that decision node's two branches. The normalized prefix determines the original prefix and every subsequent address; the argument does not assume the actual reader was given the baseline.

Each singleton drawing differs from \(f(\varnothing)\) at no more than \(u\) addresses. Thus its normalized execution has at most \(u\) one responses. The \(m+1\) inputs must terminate at different leaves because they require one negative answer and \(m\) different unique witness pairs.

Leaf transcripts are prefix-free. Pad each with zeros to length \(q\). Distinct leaves remain distinct, and padding adds no ones. There are at most \(\sum_{j\le\min(u,q)}\binom qj\) such strings. \(\square\)

Writing \(N=m+1\), this immediately gives \(q\ge\log_2N\). If \(1\le u\le\log_2N\), let \(x=u/q\le1\). Then
\[
x^u\sum_{j=0}^{u}\binom qj\le(1+x)^q\le e^u,
\]
and hence
\[
\boxed{q\ge \frac{u}{e}N^{1/u}.}
\]
For \(u=1\), the exact counting inequality gives \(q\ge m\).

The dependence on \(u\) follows from constrained observation transcripts, not from printing names. Unlimited footprint, public computation, and partner-only cache do not remove it.

### Theorem 2: attaining hierarchy

For \(B_*\), every transformed singleton is selected:
\[
C_{R_0}(B_*)=[n].
\]
After learning the raw right row, the hierarchy searches for any selected left singleton. It tries at most \(b\) children at each of \(H\) levels. Once a positive left interval is found, a selected descendant exists, so descent succeeds. An empty left row is excluded by the top-level intervals. Original-right evidence supplies the compatible right name without another selector probe. Therefore
\[
Q_h\le Hb\le h\lceil n^{1/h}\rceil\le2hn^{1/h},
\qquad u_h\le H\le h.
\]
This upper bound holds for every left row against \(B_*\), not only the singleton family. Paid private counts give \(O(h)\) total local update word work, and all drawing/updater state has \(O(n)\) packed capacity.

For a visible-change budget \(u\ge1\), set \(d=\min(u,\lceil\log_2n\rceil)\). The optimal worst-case warm probe order on the stated workload is
\[
\boxed{\Theta\!\left(dn^{1/d}\right).}
\]
For \(u\le\log_2(m+1)\), the preceding explicit lower bound gives this order. Above that range, \(dn^{1/d}=\Theta(\log n)\), and \(q\ge\log_2(m+1)\) suffices. The hierarchy attains the upper bound with at most \(d\) changed drawing marks.

This is an exact-budget statement about visible changes. Its total updater-word bound has a constant factor; the weighted formulation below handles that distinction.

### Theorem 3: uniformly optimal weighted updates and probes

Let \(U\) charge both individual drawing-cell changes and declared word operations on private updater state, so \(U\ge u\). It can measure the left update or the worse of the two sides. For \(\lambda,\mu\ge0\), not both zero, define
\[
\Phi_n(\lambda,\mu)=
\min_{1\le h\le\lceil\log_2n\rceil}
\{\lambda h+\mu hn^{1/h}\}.
\]
Over all admissible independent encodings,
\[
\boxed{\inf(\lambda U+\mu Q)=\Theta(\Phi_n(\lambda,\mu)),}
\]
with constants independent of \(n,\lambda,\mu\).

**Lower bound.** Let \(L=\log_2(m+1)\). If \(u\le L\), choose \(h=u\). This is permitted, and \(n\le2(m+1)\) gives
\[
h\le U,\qquad hn^{1/h}\le2eQ.
\]
If \(u>L\), choose \(h=\lceil L\rceil\le u\). It is also permitted; \(h\le2L\) and \(n^{1/h}\le4\), so
\[
h\le U,\qquad hn^{1/h}\le8L\le8Q.
\]
Thus \(\Phi_n\le\lambda U+8\mu Q\le8(\lambda U+\mu Q)\).

**Upper bound.** Choose the hierarchy for a minimizing integer \(h\). Its paid local update work is at most \(Ch\) for a universal constant \(C\), and its new-probe count is at most \(2hn^{1/h}\). Its weighted cost is at most \(\max(C,2)\Phi_n\). \(\square\)

This gives a quantitative design rule: high update prices favor shallow grouping; probe-heavy prices justify additional levels. The objective is local updates plus new observations. Initial loading, acquisition, output, and storage remain separate.

### 5.1 Measured frontier, including negative inputs

For \(n=256\), the generator examines every odd singleton to select the measured worst positive, then independently audits that scene and the empty negative. Requested heights yielding duplicate actual hierarchies are omitted from this table.

| Requested \(h\) | Actual \(H\) | Branch \(b\) | Full grid \(F\), per layer | Gray/parity capacity \(S\) | Worst left drawing changes | Worst new probes on the workload | Empty-row probes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 256 | 676 | 0 | 1 | 256 | 256 |
| 2 | 2 | 16 | 676 | 96 | 2 | 31 | 16 |
| 3 | 3 | 7 | 702 | 190 | 3 | 19 | 6 |
| 4 | 4 | 4 | 756 | 384 | 4 | 15 | 4 |
| 6 | 6 | 3 | 812 | 513 | 6 | 16 | 2 |
| 8 | 8 | 2 | 930 | 1,002 | 8 | 15 | 2 |

Complete retained layer capacities \(D+F+S+K\) are respectively 1,208, 1,327, 1,475, 1,765, 1,998, and 2,728 bits. Acquisition costs 256 raw-right probes. Each fresh left replacement reads 256 source bits. The snapshot replay additionally pays copied state.

For a measured score charging only visible drawing changes at price \(\rho\) and new probes at price one, \(\rho=0,4,16,256\) selects requested heights \(4,3,2,1\), with scores \(15,31,63,512\). These are exact choices among measured layouts for that score, not exact all-encoding thresholds for total word work. The weighted theorem supplies the universal constant-factor result.

Data: `artifacts/dynamic-benchmarks.json`, generated by `make_dynamic_replay.py`.

### 5.2 Scope required by the contract

\(B_*\) has \(m\) runs. Theorems 1–3 concern unrestricted rows; they are not asserted for two rows with a fixed small run bound. Section 6 gives a different warm obstruction with one run on both sides.

Canonical drawing bits relate a separately loaded replacement to the empty drawing. For a stateful update protocol, the same argument applies to branches from one fixed empty state. If the reader is told that exactly one insertion occurred, remove the negative case and replace \(m+1\) by \(m\).

Disclosing the insertion coordinate and value can identify a singleton without drawing inspection. That changes the access contract. The replay's updater receives its edit argument; the reader does not. Audit-visible transition metadata is not reader-visible evidence.

The \(O(hn^{1/h})\) warm guarantee is for \(B_*\). Arbitrary partners retain the correct \(O(n)\)-probe fallback. Eager sibling scheduling also means that an early-success execution can do more computation than its actual probe count. Worst-case search work on \(B_*\) is \(O(Hb)\), not one CPU instruction per observed cell.

## 6. Bounded runs: compactness, updates, and a different warm decision

A row with at most \(k\) runs is determined by an even boundary subset of size at most \(2k\). The number of allowable rows is
\[
N_{n,k}=\sum_{r=0}^{\min(k,\lfloor(n+1)/2\rfloor)}\binom{n+1}{2r}.
\]
A subset-index code uses \(H_{n,k}=\lceil\log_2N_{n,k}\rceil\) data cells. The supplied loader scans the raw row, extracts runs, checks the promise, ranks the boundary subset, and paints the rank. Reading both aligned codes costs at most \(H_{n,k}\) paired probes. Once the right code is learned, full reading of a new left code costs \(H_{n,k}\) probes.

General-\(k\) arithmetic is also charged. Ranking uses \(O(k)\) exact binomial evaluations and additions; unranking uses \(O(k\log n)\) exact evaluations/comparisons on integers of up to \(O(n)\) bits. Code assembly and decoding additionally process all \(H_{n,k}\) bits. The executable performs shifts/additions on those multiprecision integers; these are not unit-cost operations on a \(\Theta(\log n)\)-bit word when \(k\) grows. Their evaluation costs must be added to the source scan and probe bill. No Pascal table or source-dependent endpoint index is retained by this rank-code implementation.

For \(1\le k\le n/4\), this is \(\Theta(k\log(n/k))\), the cold optimum already identified in the request. For the lower bound, choose one odd left name and one even right name in each of \(k\) blocks of \(b=\lfloor n/(2k)\rfloor\) pairs. The negative-answer matrix is \((J-I)^{\otimes k}\), of rank \(b^k\). Every deterministic negative transcript describes a rectangle of rank at most one. At most \(4^q\) transcripts exist after \(q\) paired probes, so \(q\ge(k/2)\log_2b\). Locating a witness or certifying absence also decides this matrix.

For unrestricted rows, the complementary-pair rectangle argument supplied in the request gives \(q\ge m/2\), while bitmap scanning gives \(O(n)\).

### 6.1 Binary grouping retains the few-run cold bound

The \(b=2\) hierarchy accepts unrestricted rows and gains a better bound when the actual rows are structured. A \(k\)-run left row has at most \(2k\) transitions; at depth \(d\), at most \(\min(2^d,2k)\) intervals cross one.

An expanded interval either crosses a transition or is entirely selected on the left. In the latter case its positive right summary guarantees a witness below it, so it lies on the final successful path: the search returns before leaving that subtree. Summing transition-crossing intervals and that path gives
\[
O\!\left(\sum_d\min(2^d,2k)+\log n\right)
=O(k\log(1+n/k)).
\]
Omitting the single global root changes only a constant. Successor right selection adds at most two probes. Thus binary grouping and run coding match the cold order while making different footprint and edit choices.

### Theorem 4: compact drawings cannot have uniformly constant warm singleton queries

Let \(n=2m\) and
\[
A_i=\{2i-1\},\qquad B_i=\{2i\},\qquad i\in[m].
\]
Each row has one run; all \(A_i,B_j\) are disjoint numeric-name sets. The pair \((A_j,B_i)\) is positive exactly when \(j=i\).

Suppose the left drawing has \(M\) binary addresses and every positive query with completely known \(B_i\) takes at most \(q\) new probes. Eliminate repeats, so \(q\le M\). Then
\[
\boxed{m\le2^q\binom Mq\le(2eM/q)^q,\qquad q\ge1.}
\]
For \(q=0\), use only the first inequality, whose right side is one.

**Proof.** Fix \(i\). Record the distinct left addresses and values on its positive execution with \(B_i\). This assignment identifies \(f(A_i)\) among the singleton drawings. If another \(f(A_j)\) agreed on those addresses, the reader with that same \(B_i\) would take the identical adaptive path and falsely accept a negative pair.

Pad each assignment to \(q\) distinct addresses using true bits of its drawing. Padding preserves identification. Two padded assignments cannot coincide, since the second drawing would satisfy the first's identifying assignment. At most \(\binom Mq2^q\) assignments exist. \(\square\)

If \(M\le C\log_2m\), write \(x=q/\log_2m\). The bound gives
\[
1\le x\log_2(2eC/x).
\]
The right side tends to zero as \(x\to0\), hence \(q=\Omega_C(\log m)\). This is a uniform worst case over possible learned singleton partners and new rows, not a claim of slowness for every particular singleton.

This is not an output-length obstruction. Within the restricted family, the known right singleton already identifies the only possible positive pair; the reader still has to establish the new left membership.

### 6.2 Compactness forces some large visible edits

The empty and \(m\) odd singleton left rows need distinct drawings. If every empty-to-singleton edit changes at most \(u\) marks,
\[
m+1\le\sum_{j=0}^{\min(u,M)}\binom Mj.
\]
For \(M=O(\log m)\), the binomial estimate gives \(u=\Omega(\log m)\). Using all singleton rows strengthens the count to \(n+1\), but the odd-only example preserves wholly off-diagonal positive cases.

For \(k=1\),
\[
H_{n,1}=\left\lceil\log_2\left(1+\frac{n(n+1)}2\right)\right\rceil=\Theta(\log n).
\]
Reading or rewriting the whole rank code attains the logarithmic warm-probe and visible-change orders. The supplied general run-code updater also pays decoding, temporary row reconstruction, promise checking, and reranking. Its total machine work is not equated with its changed-bit count.

### 6.3 A row-shape change changes the preferred warm design

For completely acquired \(B\), let \(S=C_{R_0}(B)\). The aligned raw bitmap's worst new-probe count is exactly \(|S|\), even when the new left row is restricted to at most one run.

**Lower bound.** On \(A=\varnothing\), any unread candidate \(a\in S\) could instead be the legal singleton \(\{a\}\), preserving the transcript and creating a witness.

**Upper bound.** Inspect one left membership per candidate and use learned right evidence to choose its compatible right name. Stop at a positive or exclude all candidates.

Edge-only and ungrouped transformed-leaf layouts have the same order: a probe reveals at most one relevant left membership. OR grouping adds the missing search capability.

Both partners below have one run, and every loader receives raw rows:

| Learned right partner | Bitmap worst new probes | Compact one-run code | Binary hierarchy |
|---|---:|---:|---:|
| \(B=\{j\}\) | At most 2 | \(\Theta(\log n)\) in the compact-footprint uniform worst case | At most 2 via direct leaves |
| \(B=[\lfloor n/2\rfloor+1,n]\) | \(n-\lfloor n/2\rfloor+1=\Theta(n)\) | \(O(\log n)\) | \(O(\log n)\) for one-run new left rows |

For a singleton partner, the bitmap has one changed membership mark and no updater index, while hierarchy gives no asymptotic warm-query improvement. For an interval partner, hierarchy or compact coding removes the bitmap's linear new-probe requirement.

Checked empty-left negative measurements are:

| \(n\) | Bitmap, singleton | Bitmap, long interval | Run code, either partner |
|---:|---:|---:|---:|
| 16 | 2 | 9 | 8 |
| 64 | 2 | 33 | 12 |
| 256 | 2 | 129 | 16 |

At \(n=256\), exact per-layer grid footprints are 380 cells for bitmap, 90 for run code, and 930 for the binary hierarchy. The hierarchy takes two new probes on the tested empty negatives, eight on the interval-boundary positive, and nine on the tested disjoint-long-run negative. These individual counts are not claimed as its worst case over every one-run input.

Acquisition is paid: \(n\) bitmap/raw-strip probes or \(H_{n,1}\) run-code probes. A bitmap's later singleton-partner savings must repay that larger acquisition and storage cost. Every fresh raw row still reads \(n\) source bits.

Data: `artifacts/warm-baselines.json` and `artifacts/dynamic-benchmarks.json`. Their six size/partner comparisons use identical right rows.

## 7. Symbolic joins and answers for known partners

### 7.1 Bitsets and endpoint lists

Symbolic baselines receive the same raw rows and public relation. Their machine operations are priced separately from drawing probes.

For identity, bitsets test \(A\mathbin{\&}B\). For successor, they test
\[
A\mathbin{\&}\bigl(B\lor(B\gg1)\bigr),
\]
including carries between packed words. A nonzero word identifies a left name; its original right membership determines whether to return the diagonal or successor neighbor. The implementation handles word boundaries and reports packing, join operations, and packed capacity.

With \(w\)-bit word access, a scan takes \(O(\lceil n/w\rceil)\) word operations. This is not a \(\lceil n/w\rceil\)-probe algorithm on the stipulated two-bit cell device. At \(n=256,w=64\), the checked empty-left successor join takes 24 declared Boolean word operations after packing. Fresh-left packing reads 256 source bits and charges 512 shifts/ORs, with validation and control also \(O(n)\). The fixed right packed row is reused.

Endpoint extraction scans the raw row. The join merges left intervals with right intervals expanded one position to the left, using \(O(k_A+k_B)\) endpoint-record steps and \(O((k_A+k_B)\log n)\) endpoint bits. One run per side permits a constant number of comparisons after loading. The \(n=256\) fixed one-run capacity in the comparison is 20 bits, including declared count capacity. It does not receive endpoints instead of the raw row.

Changing the observation primitive to word or endpoint-record access changes the design choice. Under scalar raw loading and unit-priced end-to-end work, each replacement already costs \(\Omega(n)\) source work. On the successor family, bitmap, hierarchy, and the symbolic one-run pipeline all attain \(O(n)\) replacement processing, so probe savings alone do not imply a better asymptotic combined cost. They matter when probes, source loading, updates, and storage have the separate prices required here.

The drawing lower bounds already allow unlimited post-observation computation. Symbolic methods obtain their different read costs through their declared machine access.

### 7.2 Known-partner answer tables

A fixed right row can store answers for a paid catalogue of \(K\) left rows. This changes the workload by specifying a finite catalogue. Charge the catalogue, answer records with actual witness names, right memberships needed for later named verification, classification of each fresh raw left row, and recomputation after right replacement or compatibility changes.

The replay uses a three-row catalogue and explicit coordinate comparisons. At \(n=256\), it stores 768 catalogue bits and 57 answer bits, plus 256 right-membership bits. Its direct initial builder performs 130,818 pair tests in the singleton-right example; replacing that right row requires 196,608 pair tests. These are measured implementation costs, not lower bounds on all possible table builders.

Fixtures also supply fresh rows outside the catalogue, which use the ordinary paid bitset fallback. No identifier is inferred from the desired answer. A faster indexed catalogue would need its own storage and classification costs. Supplying a catalogue identifier directly changes the input contract. A one-bit existence table alone also fails actual-witness output and subsequent named verification.

Executable comparisons: `symbolic.py`, `make_warm_baselines.py`, and the `symbolic_replacements` / `known_catalogue` records in `artifacts/warm-baselines.json`.

## 8. Independent audit and runnable delivery

### 8.1 What independent verification establishes

`independent_dynamic_check.py` imports neither the drawing implementation nor the relation codec. It independently:

1. Decodes public \(R\), checks it against the audit matrix, and verifies exception indexes, padding, and storage charges.
2. Reconstructs intervals, headers, frames, data marks, Gray counts, parity bits, and retained occupancy capacities from the audit rows.
3. Checks each recorded probe at its physical grid position.
4. Requires cache provenance to equal exactly the predecessor's earned observations plus recorded new probes.
5. Checks unchanged-side reuse and raw-strip-only reuse after an \(R\) edit.
6. Recounts drawing changes, private counter steps/writes, net private changes, and diagnostic changes.
7. Proves semantic sufficiency from observations, separately from checking the answer on the actual audit sources.

For \(n\le6\), the last step enumerates every raw row consistent with each side's observations and tests every consistent pair. Above that threshold, it uses exact monotone-OR inference: observed zeros force their supported memberships to zero; observed positives leave nonempty positive clauses. After removing zero-forced variables, singleton clauses force memberships to one, and every remaining unforced membership can simultaneously be one. Because the two rows vary independently, these facts decide the validity of a stated witness, named answer, or negative certificate.

Every positive dynamic result must also bind the observed original left singleton and original-right membership mark. A transformed hit alone is rejected.

The unchanged legacy checker verifies the bitmap/run-code scenes. Targeted corruption tests reject missing positive evidence, invalid inherited cache, stale transformed observations after relation edits, and underreported private writes.

### 8.2 Saved verification receipts

| Audit | Dynamic replay | Warm baseline replay |
|---|---:|---:|
| Scenes | 223 | 96 |
| Reader operations | 394 | 192 |
| Replacement/reuse scenes | 112 | 84 |
| Dynamic edit transitions independently recounted | 43 | Baseline edits checked for canonical equality |
| New probes | 5,164 | 1,974 |
| Physical grid bits checked | 116,110 | 26,048 |
| Exhaustively checked operations | 240 | 0 |
| Structurally checked operations | 154 | 192 |
| Consistent source-row pairs enumerated | 6,024 | No enumeration at these sizes |

The independent local-update validator reconstructs 54 initial states and 648 sequential in-place updates, tests 12 updates with arrays that reject iteration/slicing/copying, makes four sparse/dense operation comparisons, and checks 2,049 Gray successor/predecessor states. Relation tests cover all 530 Boolean matrices of sizes one through three, 1,590 compilations across formats, and 9,348 addressed edits.

The final full unit-test suite passes all 79 tests. The complete reviewer input also produces ten separately checked scenes and fifteen reader operations, exercising unused rows, both replacement directions, and membership/compatibility edits. Its generated example output is reproducible from the supplied input and driver.

All 319 scene renderings show the full paid grids. The rendering receipt counts the three-view duplication, annotation space, dimensions, and bytes. The overview depicts two different off-diagonal witnesses, a negative after right replacement with retained left evidence, sole-witness creation/removal, and a far-edge compatibility edit. Its frontier plot reads the benchmark data directly.

The archive supplies machine-readable receipts, complete source, an input example, and `MANIFEST.sha256`. `README.md` describes the interfaces and dependencies.

### 8.3 Reproduce and inspect unused inputs

From the extracted replay directory:

~~~bash
python -m unittest discover -v
python make_dynamic_replay.py
python make_warm_baselines.py
python independent_dynamic_check.py artifacts --output artifacts/dynamic-independent-verification.json
python independent_check.py artifacts/baseline-scenes --output artifacts/baseline-independent-verification.json
python verify_dynamic_bounds.py
python render_dynamic.py
python run_q135.py examples/reviewer-case.json --out artifacts/reviewer-run
~~~

The mathematical implementation, generators, drivers, and checkers use the Python standard library. PNG rendering additionally uses Pillow. SVGs and `artifacts/scenes.html` are directly viewable.

`examples/reviewer-case.json` is a complete input with an explicit relation, raw rows, acquisition, both replacement directions, a sole-witness membership change, a compatibility edit, and named verification. Replace its rows or compatibility entries and run the same loader and independent audit.

## 9. Requirement closure

| Requested issue | Resolution |
|---|---|
| Independent preparation before partner/question | Loader arguments exclude both; probe reader excludes audit rows and updater state |
| Named verification and actual witnesses | At most two membership probes for verification; search binds original marks and returns both names |
| Negative evidence | Pruned-interval proof and exhaustive or exact structural transcript checks |
| Unbounded off-diagonal relevance | The odd/even successor family has \(m=n/2\) distinct relevant off-diagonal witnesses |
| Decision beyond cold bounds | Theorems 1–3 give a matching update/probe frontier and weighted optimum on that family |
| Bounded-run reuse comparison | Theorem 4, compact edit bound, and singleton/interval bitmap distinction |
| Public-relation choice | Exact sparse/dense storage, lookup/loading/update costs, and description lower bound |
| Consequential source/compatibility/device change | Singleton-to-interval partner, far-edge edit, unused arbitrary matrices, and priced word-access alternative |
| Fallback for every explicit relation | Relation transform, complete hierarchy traversal, original-right selector |
| Full resource separation | Public/private indexes, labels/frame, mirrors, diagnostics, caches, snapshots, computation, and output |
| Symbolic and known-pair alternatives | Paid packing/endpoints, retained partner, catalogue classification/rebuild, uncovered-row fallback |
| Fresh rows, replacements, edits, renderings, independent checks | Complete drivers and 319 saved checked scenes with reproducible receipts |

The requested decisions are resolved without a free edit-coordinate notification, unpriced partner identity, hidden source index, or substitution of common-name overlap for compatibility.
