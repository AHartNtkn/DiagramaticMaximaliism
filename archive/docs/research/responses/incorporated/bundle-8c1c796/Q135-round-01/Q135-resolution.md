# Q135 resolved — independent drawings that locate compatible names

**Disposition.** The stated finite binary-grid problem is resolved. The constructions below accept an explicit Boolean relation and raw membership rows, prepare each layer independently, verify subsequently named pairs, and return either an actual compatible pair or sufficient observed bits to exclude every pair. They support replacement, and the fixed tree layout also supports a compatibility-entry edit without changing the other layer.

The main conclusions are quantitative.

| Requirement or resource preference | Construction | Proved consequence |
|---|---|---|
| Small footprint and cheap membership edits | Aligned membership bitmap | \(n\) data cells, one changed cell per membership edit, at most two probes for a named pair |
| One probe for every named compatible pair | One cell per relation edge | Exactly \(|R|\) data cells; this footprint and degree-sized mark changes are necessary even for arbitrary encodings |
| Few contiguous runs, without restricting later input rows | Relation transform and dyadic OR trees | \(\Theta(n)\) data footprint; \(O(k\log(1+n/k))\) cold probes on identity/successor inputs with at most \(k\) runs; logarithmic membership updates |
| Small footprint under a public run promise | Enumerative code for run boundaries | \(H(n,k)=\lceil\log_2\sum_{r\le k}\binom{n+1}{2r}\rceil\) data cells and at most \(H(n,k)\) probes |
| Relation with complete compatible groups | Aligned OR forests derived from equal neighborhoods | For \(g\) blocks of size \(b\), optimal \(\Theta(g+\log b)\) cold probes and \(\Theta(n)\) footprint |

On the growing nonidentity relation \(R(i,j)\iff j=i\) or \(j=i+1\), every exact deterministic independent encoding needs
\[
\Omega\!\bigl(k\log(1+n/k)\bigr)
\]
cold probes on the \(k\)-run input class. This holds even if footprint and computation are unlimited, and even if only existence is requested. Both the run code and the tree attain that order. The lower bound uses exclusively off-diagonal compatibility edges and rows whose sets of numeric names are disjoint.

**Deliverables.** The accompanying Q135-replay.zip includes this report, the original request, complete Python programs, all binary scenes, SVG renderings, reader transcripts, comparison measurements, and the independent checker. No theorem below relies on the finite experiments alone.

## 1. Contract, conventions, and accounting

Let \(n\ge1\), with both name sets equal to \([n]\), distinguished by side. The public input is an explicit \(n\times n\) Boolean table \(R\). A left row specifies \(A\subseteq[n]\); a right row specifies \(B\subseteq[n]\). Their desired witness set is
\[
W_R(A,B)=\{(a,b):a\in A,\ b\in B,\ R(a,b)=1\}.
\]
The two names in a returned pair are side-specific. Numeric equality of names is not the compatibility definition.

The public compiler receives only \(R\), the layout choice, and an optional public run bound. The single loader interface receives only the compiled convention, its side, and its own raw row. Neither a partner nor a question is an argument. All five layouts use this interface. The tree accepts every row; its few-run analysis does not require a promise. The compressed layout has an explicit bound \(0\le k\le n\) and rejects an input violating it.

The reader receives only the convention and a function returning the two grid bits at a requested address. It does not receive source rows, endpoints, suggested witness locations, or loader working memory. Source rows saved beside a scene are **audit inputs for the independent checker**, not reader inputs. The device implementation captures grid bits only.

Correctness is for genuine outputs of these loaders. The independent checker also checks that every supplied scene is such an output. A drawing cannot establish that an inaccessible external membership source was honestly supplied to its loader.

### 1.1 Quantities kept separate

We charge:

- Public preprocessing of the explicit relation, including reading its \(n^2\) entries and building any retained indexes.
- Raw-row loading and whole-row replacement, including source reads, computation, initialized cells, and painted marks.
- A membership-bit edit, with local computation and changed/written cells distinguished.
- Occupied binary cells on each layer, and the entire finite addressable footprint, including zero cells, padding, labels, and registration.
- New paired-cell probes; source-dependent cache storage; subsequent computation; and output.

A bit-cell probe returns two bits, regardless of the amount of computation following it. Symbolic word operations are counted separately. In a word RAM with word size at least \(\lceil\log_2(n+1)\rceil\), returning two names takes two output words; their binary output length is \(2\lceil\log_2(n+1)\rceil\). The search lower bounds below are not inferred from this output length.

The replay retains the explicit matrix and paid public neighbor/incoming lists. Compact edge lists, rectangle-name lists, offsets, and inverse indexes for updates are also charged. It reports both a packed-bit accounting and the exact UTF-8 size of the serialized public convention. These are different units; Python dictionaries are not asserted to occupy the ideal packed-bit amount.

The algorithms need no source-dependent update index beyond the explicitly drawn summaries and raw strips. The replay implementation does retain a redundant \(D\)-bit data array beside each complete \(F\)-bit grid array; it charges that mirror separately, so its serialized binary layer payload is \(D+F\) bits before JSON formatting. Its immutable probe device also copies each \(F\)-bit grid, adding \(F\) snapshot bits per side while that reader exists. The audit inputs add \(2n\) source bits per saved scene. These are stored copies, not extra observations. The physical one-grid footprint is \(F\); no claim equates that number with the host program's total RAM. Temporary raw rows and rank-decoding arrays are charged as transient space. Reading and writing the one grid directly at the public address map would remove the mirror without changing the algorithms or their asymptotic bounds.

### 1.2 A concrete addressed grid

A layout uses \(D\) data cells. Let
\[
w=\max(1,\operatorname{bitlength}(\max(n,D,4,k\text{ or }0))),\qquad h=4w+1.
\]
The public binary header records \(n,D\), the layout identifier, the public run bound or \(n\), and the side. It uses exactly \(h\) cells. These values are already in the convention; inspecting them would disclose no row-dependent information.

Set
\[
C=\lceil\sqrt{D+h}\rceil,\quad
L=\lceil(D+h)/C\rceil,\quad
F=(C+2)(L+2).
\]
Header and data occupy the interior in row-major order; remaining interior cells are zero. A one-cell frame of ones supplies registration. Thus the reported footprint is exactly \(F\), and occupied storage is counted directly from each complete \(F\)-bit layer. The data address is translated to its actual grid position before a probe is answered.

There is one finite grid page per layer. An unbounded hidden collection of pages is never used. A paged implementation with a fixed page capacity would have to add all pages and their identification/registration cells; it cannot charge only the page currently viewed.

The SVGs show three enlarged views of the paid grids: left, right, and paired occupancy. Their copies, pixel dimensions, and pixel areas are separately recorded. The PNG preview adds paid-probe outlines after reading; those outlines are transcript output and are never input to a loader or reader.

## 2. Derive grouping from compatibility

For an OR-based group address \(t\), choose public name sets \(X_t,Y_t\), and paint
\[
L_t(A)=\bigvee_{a\in X_t}[a\in A],\qquad
U_t(B)=\bigvee_{b\in Y_t}[b\in B].
\]
A hit at this address is sound for existence exactly when every pair in \(X_t\times Y_t\) is compatible. Such hits are complete exactly when the chosen rectangles cover \(R\):
\[
R=\bigcup_t X_t\times Y_t.
\]

**Proof.** If an incompatible \((a,b)\) belongs to a rectangle, the singleton rows \(\{a\},\{b\}\) create a false hit. If a compatible pair belongs to no rectangle, its singleton rows create no hit. Conversely, a hit supplies at least one selected name from each side of a compatible rectangle. ∎

This derives a grouping restriction from the relation, rather than assigning a meaning to an arbitrary visual coincidence.

The compiler obtains a canonical cover without solving a hard optimization problem: group left names having identical nonempty neighborhoods. Each left class \(X_t\), with its common neighborhood \(Y_t\), gives one complete rectangle. The cover is verified by its construction from the explicit table. The left classes are disjoint, and
\[
\sum_t(|X_t|+|Y_t|)\le n+|R|.
\]
This is not claimed to be a minimum rectangle cover.

### 2.1 Why existence marks do not locate a pair

For successor compatibility, the \(n\) groups
\[
X_i=\{i\},\qquad Y_i=\{i,i+1\}\cap[n]
\]
suffice for existence. At address \(i\), however, both
\[
A=\{i\},\ B=\{i\}
\quad\text{and}\quad
A=\{i\},\ B=\{i+1\}
\]
give the observed pair \((1,1)\). Their required witness pairs differ.

Thus a hit address alone does not identify its right witness. Reading source-bound selector marks repairs the loss. If the hit address itself must specify the witness without further evidence, every nonempty rectangle must be a singleton pair: test its singleton input pairs. One cell per edge then suffices and is necessary within that hit-address-only scheme. Section 6 proves a stronger storage theorem without assuming OR marks.

## 3. A fixed tree layout for every explicit relation

Define the relation-dependent right support
\[
C_R(B)=\{i:\exists j\in B,\ R(i,j)=1\}.
\]
Let \(P=2^{\lceil\log_2 n\rceil}\). Use a complete binary tree with \(P\) leaves, padding leaves above \(n\) with zeros. The heap node \(v\) has data address \(v-1\), and \(I_v\) is its interval of leaf names.

The left layer paints
\[
L(v)=[A\cap I_v\ne\varnothing],
\]
and the right paints
\[
U(v)=[C_R(B)\cap I_v\ne\varnothing].
\]
An additional \(n\)-cell strip on **each** layer records that side's original membership row. Hence
\[
D=2P-1+n<5n;
\]
when \(n\) is a power of two, \(D=3n-1\).

The left tree is independent of \(R\). The right tree incorporates compatibility before the partner is known. This is legitimate preprocessing of its own row against the public relation, not a joint answer computation.

### 3.1 Named verification

For a subsequently named \((a,b)\), evaluate public \(R(a,b)\). If false, reject with no probes. Otherwise inspect the left tree leaf for \(a\) and the right raw-membership cell for \(b\). At most two probes establish the answer. A probe may disclose useful bits on both sides, which are retained.

### 3.2 Located search and negative certificates

Start at the root. At each visited node:

1. If an observed or cached side bit is zero, discard the interval.
2. If both bits are one and the node is internal, search its left child and then its right child, stopping at the first witness.
3. If both bits are one at leaf \(i\), inspect right raw-membership cells for the public neighbors of \(i\) until finding a one. Return \((i,j)\).

A cached zero on an unchanged layer suffices for step 1; the new partner need not be inspected there.

**Positive correctness.** The left leaf says \(i\in A\). The right transformed leaf says at least one neighbor belongs to \(B\), so the final search terminates. The inspected right raw bit establishes the returned \(j\in B\), and the public edge establishes \(R(i,j)\).

**Negative correctness.** A failed depth-first search has a pruned frontier whose intervals partition all leaves. Each frontier interval has a known zero on at least one side. A left zero excludes every selected left name in that interval. A right zero excludes every selected right neighbor of every left name in the interval. For any proposed \((a,b)\), the frontier interval containing \(a\) excludes either \(a\in A\) or its compatibility with a selected \(b\). Thus the observations exclude every possible witness. No complete decoding of either row is needed. ∎

For an arbitrary explicit relation, all tree addresses plus at most \(n\) raw-right addresses suffice: \(q\le D=O(n)\). This is a correct fallback for every relation, including relations with isolated names. The simpler bitmap fallback in §8 also works.

### 3.3 The successor relation is not treated as equality

For identity, \(C_R(B)=B\). For successor compatibility,
\[
[C_R(B)]_i=B_i\lor B_{i+1},\qquad B_{n+1}=0.
\]
A right run \([s,t]\) becomes \([\max(1,s-1),t]\). Overlapping transformed intervals are merged; their number cannot increase.

In particular,
\[
A=[1,m],\qquad B=[m+1,n]
\]
are disjoint but have the unique witness \((m,m+1)\). Their tree supports intersect only at \(m\). Search follows one possible witness path, inspecting at most two children per level and at most two raw-right cells:
\[
q\le 2\lceil\log_2 n\rceil+3.
\]
Deleting \(m\) from \(A\), or \(m+1\) from \(B\), erases the sole witness. A separated negative pair such as \(A=[1,m], B=[m+2,n]\) has a logarithmic certificate as well.

### 3.4 Few-run bound under the same unrestricted loader

Let the padded left row have at most \(k\ge1\) runs. It has at most \(2k\) transitions between adjacent bits. At tree depth \(d\), disjoint node intervals that include both a zero and a one must each cross a transition. Their number is at most \(\min(2^d,2k)\).

An expanded node has both OR bits one. It cannot be all zero in \(A\). If it is all one in \(A\), its positive right summary guarantees a witness below it, so the search returns before leaving its subtree. Every such expanded node therefore lies on the eventual witness path; there are at most \(\log_2 P\) of them. All other expanded nodes cross a transition.

Writing
\[
M=\sum_{d=0}^{\log_2P-1}\min(2^d,2k),
\]
a negative search uses at most \(1+2M\) tree probes, and a positive search at most \(1+2(M+\log_2P)\). Splitting the sum at \(d\approx\log_2 k\) gives
\[
q_{\rm tree}=O\!\left(k\log(1+n/k)\right).
\]
For the successor relation, selecting the right name adds at most two probes. For an arbitrary relation it adds at most the located left name's degree. The bound also follows from the right run count for successor compatibility because its transformed support has no more runs.

The empty left row needs at most one root probe, and needs none on later replacements if that zero root is cached. The code also answers an empty public relation with zero probes.

### 3.5 Loading, membership edits, and compatibility edits

Let \(m=|R|\), \(d_i=|N_R(i)|\), and \(d^-_j=|\{i:R(i,j)=1\}|\).

| Operation | Source/mark work, after public indexes exist |
|---|---|
| Load or replace left row | \(n\) raw-bit reads and \(O(n)\) tree/strip work |
| Load or replace right row | \(n\) raw-bit reads and \(O(n+m)\) computation |
| Change \(A_a\) | Raw cell plus its tree path: \(O(\log n)\) local reads/writes |
| Change \(B_b\) | Recompute affected transformed leaves and paths: \(O(1+\sum_{i:R(i,b)=1}d_i+d^-_b\log n)\) |
| Change one entry \(R(u,v)\) | Recompute transformed leaf \(u\), then its path: \(O(d'_u+\log n)\) local repair |
| Named verification | At most two new probes |
| General witness search | \(O(n)\) new probes; tree traversal plus neighbor selection |

For identity/successor, degrees are at most two, so either membership edit takes \(O(\log n)\) local work. A single extra compatibility edge makes the affected degree at most three.

Changing \(R(u,v)\) changes no left mark and no raw-membership mark. Only the transformed-right leaf \(u\) and its ancestors may change. Retain old left observations, raw-right observations, and transformed-right observations outside that path. Recheck the public compatibility entry of any old witness.

The executable compatibility-edit API conservatively retains only left evidence. It also recompiles the public convention from the explicit table, charging \(n^2\) source-entry reads, instead of implementing an incremental public-index maintenance routine. Its reported local mark repair is separate from that recompilation. Likewise, replay snapshots copy arrays to preserve both scenes; their copied-cell count is separate. The membership-edit API's in-place option avoids snapshot copying and maintains occupancy counts incrementally.

Occupied payload is exactly
\[
\sum_vL(v)+|A|,\qquad \sum_vU(v)+|B|.
\]
For a support \(S\), at most \(\min(2P-1,|S|(\log_2P+1))\) tree nodes are occupied. The fixed zero cells still count toward footprint.

## 4. Compact coding of runs

A length-\(n\) row with exactly \(r\) maximal runs
\[
[l_1,t_1],\ldots,[l_r,t_r]
\]
corresponds bijectively to the \(2r\)-element boundary subset
\[
\{l_1-1,t_1,\ldots,l_r-1,t_r\}\subseteq\{0,\ldots,n\}.
\]
The endpoints alternate entry and exit boundaries, so the inverse is unique.

Consequently the number of rows with at most \(k\) runs is
\[
F(n,k)=\sum_{r=0}^{\min(k,\lceil n/2\rceil)}\binom{n+1}{2r},
\qquad H(n,k)=\lceil\log_2F(n,k)\rceil.
\]
For \(k=0\), the sole row is empty and \(H=0\). For the unrestricted class, \(F=2^n\) and \(H=n\).

For sorted boundaries \(b_1<\cdots<b_{2r}\), encode
\[
\operatorname{rank}(A)=
\sum_{s<r}\binom{n+1}{2s}
+\sum_{j=1}^{2r}\binom{b_j}{j}.
\]
The second sum is the colexicographic rank of a fixed-size subset. To see the formula, count subsets by their largest element, subtract \(\binom{b_{2r}}{2r}\), and recurse on the remaining boundary subset. This also gives the inverse: identify the run-count range, then greedily choose the largest admissible boundary at each step.

Each layer paints its rank in \(H\) aligned little-endian binary cells. Reading these cells recovers both rows. Named verification checks the recovered intervals. For successor search, merge the left interval list against the right intervals expanded one place to the left. If \([l,t]\) meets \([\max(1,s-1),u]\), choose
\[
a=\max(l,\max(1,s-1)),\qquad b=\max(a,s).
\]
Then \(a\in A,b\in B\), and \(b=a\) or \(b=a+1\). A failed merge proves all interval pairs incompatible. An arbitrary \(R\) is handled after decoding by the ordinary explicit relation join.

This gives \(q\le H\) for both tasks and a fully source-bound certificate: the acquired code bits determine the exact membership rows. A previously decoded unchanged row remains usable, but the new partner's code generally still needs \(H\) probes.

### 4.1 Arithmetic and input costs are real

Extracting runs from a raw row reads all \(n\) bits in the worst case. Rank computation uses \(O(k)\) exact binomial evaluations and additions. The implemented inverse uses \(O(k\log n)\) binomial evaluations/comparisons, with integers of at most \(O(n)\) bits. These are not unit-cost operations on a \(\Theta(\log n)\)-bit RAM.

One can precompute a Pascal table, but a full table has \(\Theta(n^2)\) integer entries and an \(O(n^3)\)-bit storage upper bound; that is additional public preprocessing and storage. The executable does not retain such a table. It calls exact integer arithmetic on demand. The report's probe bound does not claim to be its bit-operation running time.

An edit decodes, changes the row, and re-encodes. The reference implementation uses a transient \(n\)-bit array and writes all \(H\) code cells; it does not retain a hidden source bitmap. A run count exceeding the public bound is rejected. Use the unrestricted tree or bitmap when that promise is unavailable.

## 5. An all-encoding lower bound for nonidentity compatibility

The next theorem applies to **every** pair of independent binary encodings, not only the five implemented layouts.

Let
\[
t=\lfloor n/2\rfloor,\qquad x_i=2i-1,\qquad y_i=2i,\quad 1\le i\le t.
\]
Under successor compatibility,
\[
R(x_i,y_j)=1\iff i=j.
\]
Every selected compatibility edge is off-diagonal. Every restricted left row consists of odd names and every restricted right row of even names, so their numeric-name sets are disjoint.

For
\[
\mathcal F=\{S\subseteq[t]:|S|\le k\},
\]
take \(A_S=\{x_i:i\in S\}\) and \(B_T=\{y_i:i\in T\}\). Each row has at most \(k\) singleton runs. A compatible pair exists exactly when \(S\cap T\ne\varnothing\).

Define the negative-answer matrix
\[
D_{S,T}=[S\cap T=\varnothing],\qquad
Z_{S,U}=[U\subseteq S].
\]
Ordered by increasing cardinality, \(Z\) is triangular with diagonal one. Moreover,
\[
D=Z\,\operatorname{diag}((-1)^{|U|})\,Z^{\mathsf T},
\]
because its \((S,T)\) entry is
\[
\sum_{U\subseteq S\cap T}(-1)^{|U|}
=(1-1)^{|S\cap T|}.
\]
Hence
\[
\operatorname{rank}_{\mathbb R}D
=|\mathcal F|
=\sum_{r=0}^{\min(k,t)}\binom tr.
\]

A fixed adaptive probe transcript determines its addresses and observations. Its constraints on the left encoding involve only \(S\); its constraints on the right involve only \(T\). The input pairs reaching a transcript leaf therefore form a Cartesian product. Each exact negative leaf contributes a rank-at-most-one rectangle indicator. The sum of these indicators is \(D\).

A depth-\(q\) paired-bit decision tree has at most \(4^q\) leaves. Rank subadditivity now gives
\[
\boxed{\quad
q\ge
\left\lceil \frac12\log_2
\sum_{r=0}^{\min(k,t)}\binom tr
\right\rceil.\quad}
\]

This already bounds existence, so it also bounds locating a witness or giving a complete negative certificate. No restriction on placement, code complexity, storage, or local computation was used.

For unrestricted rows, the sum is \(2^t\), yielding \(q\ge\lceil t/2\rceil=\Omega(n)\). For \(1\le k\le\lceil n/2\rceil\), it gives
\[
q=\Omega(k\log(1+n/k)).
\]
For \(k\le t/2\), use \(\binom tk\ge(t/k)^k\); for larger \(k\), at least half of all \(t\)-subsets are included. The finite small \(n\) exceptions do not affect the growing-family statement.

Conversely,
\[
H(n,k)=O(k\log(1+n/k)).
\]
For \(k\le n/4\), bound the number of boundary subsets of size at most \(2k\) by the binomial-sum estimate \((e(n+1)/(2k))^{2k}\). For larger \(k\), use \(H\le n\). Together with the constructed decoder and the lower bound, this proves the matching order for both the rank code and the tree's few-run search.

The theorem is deterministic and exact. It also covers a zero-error algorithm with a bounded worst-case probe count by fixing a random tape correct on the finite input set. No expected-probe or bounded-error randomized lower bound is asserted.

## 6. Footprint, ink, one-probe verification, and updates

### 6.1 Named verification forces injective layers

Assume every name on a side has a compatible partner and singleton partner rows are legal. If two different left rows received the same marks, choose a differing name \(a\), a compatible \(b\), and right row \(\{b\}\). The subsequently named pair \((a,b)\) needs different answers, which identical marks cannot supply.

Thus each layer is injective on its allowed row family. For identity and successor,
\[
M\ge n\quad\text{for unrestricted rows},\qquad
M\ge H(n,k)\quad\text{for the run promise}.
\]
Here \(M\) is the number of binary addresses that may encode the row. The rank code attains the second data-cell bound exactly. Its paid header and frame give total footprint \(\Theta(H)\) when \(k\ge1\); they do not hide extra row information.

If every row uses at most \(s\) occupied cells among \(M\) addresses, injectivity requires
\[
\sum_{j=0}^{s}\binom Mj\ge F(n,k).
\]
This is a direct tradeoff between ink and addressable space. Encoding information in the positions of a few marks does not eliminate the need to charge those possible positions.

### 6.2 Exactly one named-pair probe requires \(|R|\) addresses

Assume the empty row and every singleton row are legal on both sides. This holds for unrestricted rows and for run promises with \(k\ge1\); the \(k=0\) class is excluded. Suppose every compatible named pair can be verified from a cold start in at most one probe. Its address \(c(a,b)\) is determined before any row-dependent observation.

Fix the right row to \(\{b\}\). The one observed left bit must distinguish \(A_a=0\) from \(A_a=1\) for every allowed left row. Since that bit is binary, it equals either \(A_a\) or its complement. Fixing the left row to \(\{a\}\) similarly forces the right bit at that address to be \(B_b\) or its complement.

On the empty row and singleton rows, two different membership coordinates are neither equal nor complements. Therefore an address cannot verify two different compatible pairs:
\[
\boxed{M\ge |R|.}
\]
Changing membership of \(a\) must change the distinct address assigned to every edge incident with \(a\). Consequently
\[
\boxed{\text{left changed cells}\ge\deg_R(a),\qquad
\text{right changed cells}\ge\deg_R(b).}
\]
When the full row is also legal, as it is in both stated classes, the empty and full left rows have complementary values at the mandatory edge addresses, so at least one uses \(|R|/2\) occupied cells there.

**Attainment.** Allocate one address to each edge \((a,b)\), paint \(A_a\) on the left and \(B_b\) on the right. One observation verifies it, and a flip changes exactly its incident addresses. The replay implements compact row-major edge addresses and pays for the edge list and inverse update indexes.

For successor compatibility this is \(2n-1\) data cells instead of the bitmap's \(n\). For a complete relation it is \(n^2\) instead of \(n\). The bitmap pays at most two probes and changes one cell per flip. Thus the one-versus-two-probe choice has a proved footprint and update consequence, independent of encoding style.

### 6.3 Compact one-run drawings cannot have constant changed-cell updates

Assume the empty row and every singleton row are legal. Let \(u\) be the maximum number of cells changed by inserting one name into the empty row. The empty code and all \(n\) singleton codes are distinct, and all lie in a Hamming ball of radius \(u\) around the empty code. Therefore
\[
\boxed{\sum_{j=0}^{u}\binom Mj\ge n+1.}
\]

If \(M\le C\log_2(n+1)\) for a fixed constant \(C\), this forces \(u=\Omega(\log n)\): if \(u=o(\log n)\), the bound \(\sum_{j\le u}\binom Mj\le(eM/u)^u\) has logarithm \(o(\log n)\), contradicting the displayed inequality.

For the one-run class,
\[
F(n,1)=1+\frac{n(n+1)}2,\qquad H(n,1)=\Theta(\log n).
\]
The rank code changes at most \(H=O(\log n)\) data cells, attaining this worst-case order. The bitmap uses \(n\) cells and changes one. The tree reserves \(\Theta(n)\) cells to obtain both structured search and logarithmic updates. The lower bound is worst-case; it does not say every compact-code edit changes all its bits.

A singleton edit can create or remove the only witness by choosing an appropriate singleton partner. Thus this update tradeoff applies to the demanded semantic event.

### 6.4 Raw-row preprocessing cannot be replaced by free endpoint extraction

In the materialized raw-bit source model, a loader that has read an empty row except for position \(a\) cannot distinguish it from the valid singleton row \(\{a\}\). Named verification on identity or successor requires different encodings. Therefore raw loading and whole-row replacement need \(n\) source-bit inspections/transfers in the worst case, even under a one-run promise.

This is an input-access statement, not a claim that a machine needs \(n\) CPU instructions for a bulk copy. Supplied endpoint lists or an already usable source bitmap change the source interface and its transfer accounting. The same change must be offered to every competitor.

## 7. A relation-derived forest with another tight growing-family bound

Suppose
\[
n=gb,
\]
and compatibility means that the two names belong to corresponding blocks of \(b\) consecutive names. This is a nonidentity relation for \(b\ge2\), with \(gb^2\) edges.

The equal-neighborhood compiler produces exactly these \(g\) rectangles. In each rectangle, place aligned OR trees over its left and right name lists, padding to the next power of two. A group root reports whether that side has any member in the group. Scan roots until both bits are one.

Then locate one marked leaf independently on each side. Given a positive parent, inspect its left child. A one selects that child; a zero implies the right child is positive. Finally inspect the chosen leaf if its positivity has only been inferred. This binds each returned name to an observed membership mark.

For power-of-two \(b\),
\[
D=g(2b-1)=2n-g.
\]
For other \(b\), \(D<4n\). Named verification uses at most two leaf probes; different blocks are rejected from public \(R\). Search uses
\[
q\le g+2\lceil\log_2 b\rceil+2.
\]
A negative certificate consists of all group roots, each with a known zero. Raw loading is \(O(n)\); a flip follows one group path in \(O(\log b)\). The executable stores and charges inverse leaf-location lists; arithmetic block addressing can replace them after checking the block formula against the explicit table.

### 7.1 Optimality over arbitrary independent encodings

Restrict each side to one designated name per block. The induced relation is identity on \(g\) names. The rank proof in §5 gives \(q\ge g/2\), already for existence.

Next restrict both rows to singletons in one block. There are \(b^2\) different required witness pairs. A deterministic leaf returns only one of them, so \(4^q\ge b^2\), or \(q\ge\log_2 b\).

Together,
\[
q=\Omega(g+\log b).
\]
The forest attains that bound. Named verification forces injective layers on unrestricted rows, so \(M\ge n\); its \(\Theta(n)\) data footprint is also optimal in order.

The first term is a search/exclusion lower bound, not an output-length bound. The second term is the additional price of identifying which compatible names were selected.

For comparison, a reader restricted to the plain aligned membership bitmap needs all \(n\) probes on the all-empty pair: an unread address \(i\) could instead have both bits one, and \(R(i,i)=1\). The alternative singleton rows are legal even under a one-run promise. For \(g=b=\sqrt n\), the forest improves this \(n\)-probe worst case to \(\Theta(\sqrt n)\).

For arbitrary \(R\), the canonical equal-neighborhood forest has
\[
D=O(n+m),\qquad q=O(g+\log n),
\]
where \(g\) is the number of distinct nonempty neighborhoods. Loading and update routing include the paid name lists and inverse indexes. It is a valid alternative, not a universal space optimum. A relation edit can change its address meanings; recompilation requires fresh raw rows or separately retained source rows, and old address-based evidence must then be discarded or explicitly remapped.

## 8. Fair competitors and design choices

### 8.1 Common-source comparison

Write \(\ell=\lceil\log_2(n+1)\rceil\). The table gives data resources before the explicit header/frame addition. Public matrix and indexing costs are additional in every row.

| Method | Data storage/footprint | Cold inspection or join cost | Single-bit edit | Raw-row loading |
|---|---:|---:|---:|---:|
| Aligned bitmaps | \(n\) cells | At most \(n\) probes, then \(O(n+m)\) join work; named pair at most 2 probes | 1 changed cell | \(n\) source reads |
| Compact edge cells | \(m\) cells | At most \(m\) probes; named pair 1 probe and \(O(\log m)\) public address lookup | Exactly the endpoint degree changed cells, with paid inverse index | \(n\) reads plus degree-weighted writes |
| Relation tree and raw strips | \(2P-1+n\) cells | \(O(n)\) generally; \(O(k\log(1+n/k))\) on identity/successor few-run inputs | \(O(\log n)\) for identity/successor | \(n\) reads; left \(O(n)\), right \(O(n+m)\) work |
| Run-rank code | \(H(n,k)\) cells | \(H\) probes plus exact decoding and join computation | Recode; at most \(H\) data writes | \(n\) reads plus ranking |
| Flat endpoint records | \(2k\ell\) cells plus count, under fixed capacity \(k\) | \(O(k\ell)\) bit probes, or \(O(k)\) word-record operations on a different device | List shifts may cost \(O(k)\) records; balanced indexes require paid pointers/tree state | \(n\) reads to extract runs |
| Word-packed symbolic bitsets | \(n\) bits per row, rounded to words | \(O(\lceil n/w\rceil)\) word operations for identity/successor | \(O(1)\) word operations | \(n\) raw-bit reads, or \(\lceil n/w\rceil\) reads if input is word-addressable |
| Symbolic OR indexes identical to the drawings | Same stored OR bits/indexes | Same algorithmic search bounds | Same local updates | Same preprocessing |

No intrinsic computational advantage over a symbolic program with the same indexes is claimed. The gain comes from which row-dependent summaries are prepared and from what an inspection returns.

For successor bitsets, compute \(A\mathbin{\&}(B\mathbin{|}(B\gg1))\), handling cross-word carries. A set bit gives the left name; reading its original \(B\) bit distinguishes \(b=a\) from \(b=a+1\). The runnable baseline charges six word operations per tested word before locating a set bit, plus declared count-trailing-zero and membership-test operations. It packs both rows from the same raw source.

The endpoint baseline similarly extracts runs from raw rows and uses the interval join of §4. It reports comparisons, endpoint bits, and count fields. Variable-length records do not justify charging a fixed drawing only for its used addresses: absent a promise, its maximum addressable capacity must also be charged.

For arbitrary \(R\), bitmaps recover both rows in at most \(n\) paired probes and then enumerate compatible edges using the paid public list. This provides the requested simple universal fallback for both tasks.

### 8.2 A concrete policy, without a nonexistent universally best layout

The executable's public auto policy uses a run code when a run bound is explicitly supplied. Otherwise it uses the fixed tree for verified identity/successor tables, a forest when its root-plus-selector bound is less than a bitmap scan, and a bitmap fallback. The empty relation uses zero data cells through the forest convention.

This policy sees \(R\) and public parameters only. Users can select any of the five public layouts to change the resource preference. The proved conflicts in §6 explain why no single choice simultaneously minimizes footprint, named-verification probes, and edit work.

### 8.3 Consequential source and device changes

If the source directly supplies \(k\) endpoint records, run extraction no longer needs a scan of \(n\) raw bits; that benefit applies to both symbolic and drawn endpoint/rank constructions. Endpoint validity checking and integer encoding still cost work. If the original source bitmap is itself allowed to serve as the final addressed layer, a zero-copy handoff changes loading cost but does not create tree summaries for free.

If each device inspection returns \(w\) bits from each layer instead of one, the rank argument becomes
\[
q\ge \frac{\log_2|\mathcal F|}{2w}.
\]
For unrestricted successor inputs, word-packed bitmaps attain \(\Theta(\lceil n/w\rceil)\) probes with the described word operations. The bit-cell \(\Omega(n)\) lower bound must not be reused unchanged after that device change.

An interval-OR oracle would also change the primitive device. Implementing it by the same stored tree has the same storage, preprocessing, and update costs; implementing it by scanning a raw interval pays the scan. Neither version is a free visual operation under the original contract.

## 9. Replacement, cached evidence, and stored pair answers

An observation is bound to a side, a particular immutable layer revision, and a public address. Replacement is an explicit operation. Discard observations of the replaced layer; retain observations of the unchanged layer with unchanged address meanings. The replay checks both the unchanged bits and the exact provenance of every retained cache entry.

A previous positive answer alone does not verify the new partner. Its cached left membership can be reused, but new right evidence is needed. A previous negative answer alone also does not transfer. Its underlying left-zero facts may transfer and exclude parts of the new search.

For a forest whose left roots have all been acquired, let \(s_A\) be the number of positive left roots. A new negative partner needs at most \(s_A\) new root probes. A positive partner costs at most
\[
s_A+2\lceil\log_2b\rceil+2,
\]
with further savings when the needed left selector evidence is cached. If every left root is zero, every future partner is rejected with zero new probes. A positive search that stopped early has not acquired the unvisited roots; it receives no such credit.

For a fully acquired bitmap, let
\[
N_R(A)=\bigcup_{a\in A}N_R(a).
\]
Inspecting the new partner only at these names suffices, with at most \(|N_R(A)|\) new probes and charged computation to form the candidate set. The supplied baseline deliberately performs its full scan; this stronger warm comparator is included in the analysis.

Store cache values and their addresses. A deduplicated log of \(q\) observations needs \(O(q\log(D+1))\) bits; a fixed cache array with validity flags can use \(O(D)\). Decoded endpoints or rows are also source-dependent cache state, not free convention.

The replay deliberately serializes complete cache snapshots before and after each operation. If their record counts are \(C_{\rm before}\) and \(C_{\rm after}\), those snapshots add \(\Theta(C_{\rm before}+C_{\rm after})\) record-copying/output work and \(O((C_{\rm before}+C_{\rm after})\log(D+1))\) binary payload bits per operation, even when no new probe occurs. Creating the immutable probe device also copies both grids in \(O(F)\) work. The resource summaries record these copy counts and each complete scene's JSON byte length. A zero-new-probe result is not a zero-computation or zero-output claim.

### 9.1 A cache-aware lower bound

If the reusable initial state has at most \(K\) possible values as the unchanged left row varies, and is independent of the new right row, then the §5 proof has at most \(K4^q\) negative transcript rectangles. Therefore
\[
\log_2K+2q\ge
\log_2\sum_{r\le\min(k,t)}\binom tr.
\]
For a \(c\)-bit cache, replace \(\log_2K\) by \(c\). A fully learned left row can remove the cold lower bound. There is no unconditional linear new-probe bound after every replacement.

### 9.2 Known-partner answer tables

A table storing one witness-or-negative record for each of \(p\) already known left rows can make a later right search cheap. It changes what is public: the catalogue costs \(pn\) membership bits, its identifiers must be acquired or derived, and each right layer needs
\[
p(1+2\ell)
\]
answer bits. A new right row must recompute these records. Joins using a paid edge index cost \(O(p(n+m))\). The supplied catalogue baseline instead scans the explicit matrix and has \(O(pn^2)\) worst-case computation; its actual pair-test counter is recorded. Incremental maintenance requires additional charged state or recomputation.

The right drawing must also preserve membership evidence, for example its \(n\)-bit raw row, if it is to verify arbitrary subsequently named pairs. An answer record alone says nothing about all the other named pairs.

This is a useful bounded-catalogue workload, not a solution for an unannounced new left row absent from the catalogue. The provided known-partner baseline explicitly charges the catalogue, records, source reads, and join tests, and recomputes records after replacement.

In principle, storing a record for **every** possible left row preserves independence even with an unknown partner. It uses exponential footprint and loading work. Once the left row has been learned, a record supports warm witness retrieval in \(O(\log n)\) bit probes, or existence in one bit probe. Charging this space explains why a cold lower bound cannot be promoted to a universal warm lower bound.

## 10. Executable evidence

### 10.1 Reproduction

Python 3.10 or later and the standard library suffice for loaders, readers, SVG generation, tests, and independent checking. Pillow is needed only to regenerate the optional PNG preview.

From the extracted q135-replay directory:

~~~bash
python -m unittest discover -v
python make_replay.py
python run_case.py artifacts/fresh-input.json artifacts/scenes/reviewer_fresh.json
python render_scenes.py
python independent_check.py artifacts --output artifacts/independent-verification.json
~~~

To regenerate the PNG:

~~~bash
python render_preview.py
~~~

To test unused inputs, edit a copy of the provided fresh-input JSON, preserving its explicit relation and raw-row fields, and pass it to run_case.py. Its optional questions can name arbitrary pairs. The same compiler and loaders are used. No scene-specific loader or partner-aware preparation path exists.

The API also exposes flip with an in-place option, and change_relation. A compact edge/forest relation edit explicitly requires fresh raw rows because names that were isolated under the old relation may have left no recoverable membership mark. The fixed tree and bitmap preserve those bits and do not need that reload.

### 10.2 What the independent checker establishes

The checker imports no production loader or reader. It independently reconstructs:

- Relation edges, equal-neighborhood groups, heap intervals, and run-boundary ranks.
- Every data bit, binary header bit, padding bit, and registration bit.
- Each probe response, exact probe count, earned cache, and replacement provenance.
- Truth of the returned result and sufficiency of its acquired evidence.

For \(n\le6\), it enumerates every legal row pair consistent with the transcript. A reported witness must be valid in every consistent pair, a reported negative must have no witness in any consistent pair, and named verification must have the same Boolean answer in every consistent pair.

For larger OR-based scenes, it derives the exact membership-index set ORed at each observed address. Zero clauses force membership zeros; positive clauses must remain satisfiable. It checks that a returned membership is forced, or that every compatible pair has at least one impossible endpoint. For larger rank scenes, fully observed codes are decoded independently. The report distinguishes these structural checks from exhaustive enumeration.

Mutation tests reject a flipped probe response, a forged witness, missing necessary negative evidence, stale partner cache, unearned cache entries, discounted probes, and altered grid marks.

### 10.3 Recorded checks

The delivered verification run has:

| Check | Result |
|---|---:|
| Unit tests | 23 passed |
| Independently checked scene files | 77 |
| Independently checked operations | 185 |
| New paired-cell probes checked | 674 |
| Complete layer grids checked | 154 |
| Grid bits reconstructed and compared | 12,882 |
| Operations checked by all-consistent-row enumeration | 82 |
| Consistent scene pairs considered in those checks | 12,620 |
| Larger operations checked by exact structural evidence | 103 |
| Scenes with retained evidence from a prior scene | 31 |
| SVG scene renderings | 77 |
| Small rank-factorization entries checked | 79,064 |

The growing-family benchmark scenes are also checked by the independent evidence checker during regeneration; their summary records say so. Finite checks supplement the all-\(n\) arguments.

### 10.4 Actual comparisons

For adjacent long runs under successor compatibility, the following are cold search counts. The run code uses the public promise \(k=1\). The bitmap and tree retain their unrestricted loaders.

| \(n\) | Bitmap probes | Tree probes | Run-code probes | Bitmap data cells | Tree data cells | Run-code data cells |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 16 | 10 | 8 | 16 | 47 | 8 |
| 64 | 64 | 14 | 12 | 64 | 191 | 12 |
| 256 | 256 | 18 | 16 | 256 | 767 | 16 |
| 1,024 | 1,024 | 22 | 20 | 1,024 | 3,071 | 20 |

At \(n=1{,}024\), their **full** grid footprints are respectively 1,225, 3,364, and 110 cells. Each still reads 1,024 raw source bits when loading a fresh row. Public relation/index storage is separately recorded.

The tree does not dominate a bitmap scan: on the alternating negative benchmark at \(n=1{,}024\), it uses 1,535 probes, versus 1,024 for the bitmap. This is consistent with both having linear worst-case cost.

For the block relation with \(g=b=\sqrt n\), an all-empty negative scene uses \(g=4,8,16,32\) forest probes at \(n=16,64,256,1{,}024\), versus \(n\) bitmap probes. The forest data-cell counts are \(28,120,496,2{,}016\). These measured negative cases exhibit the group-search term; the singleton witness family in §7 supplies the additional selector lower bound.

The replay also records the following concrete changes:

| Scene/action | Result and new probes |
|---|---|
| \(n=6\), fixed \(A=\{2,5\}\), successor, \(B=\{3\}\) | Tree returns \((2,3)\), 7 probes |
| Replace only \(B\) by \(\{6\}\) | Returns \((5,6)\), 7 new probes with retained left evidence |
| Replace only \(B\) by \(\{1,4\}\) | Negative, 6 new probes |
| \(n=64\), \(A=[1,32],B=[33,64]\) | Returns unique \((32,33)\), 14 probes |
| Delete right membership 33 | Negative, 3 new probes; 15 local data writes, 7 changed cells |
| Restore right membership 33 | Returns \((32,33)\), 14 new probes |
| \(n=16\), add compatibility entry \(R(2,13)\) with singleton rows \(\{2\},\{13\}\) | Returns \((2,13)\), 9 new probes; left grid unchanged; 5 right-tree writes, 4 changed cells |
| Remove that compatibility entry | Negative, 2 new probes; left grid unchanged |
| Block forest, fixed \(A=\{18\}\), replace \(B=\{21\}\) by \(\{23\}\) | Required witness changes from \((18,21)\) to \((18,23)\); replacement uses 4 new probes |
| Block forest with fully observed empty left roots, replace right by the full row | Negative with 0 new probes |

The displayed local-write counts exclude neither work nor cost: snapshot copies and public recompilation are recorded in separate fields. For the long-run deletion, preserving the old scene copies 480 cells. For the \(n=16\) relation edit, the implementation rereads 256 public table entries and copies 314 layer cells before its local repair.

## 11. Completion ledger

| Issued obligation | Resolution |
|---|---|
| Separate preparation; unknown partner and question | Compiler/loader/reader separation, §1 and executable API |
| Reusable unchanged drawing | Fixed addresses, explicit cache provenance, §§3 and 9 |
| Price \(R\), raw loading, bit edits, replacements separately | §§1, 3.5, 4.1, 8; per-scene resource/update records |
| Binary addressed grid; all labels, pages, registration paid | Exact finite grid formula, §1.2 |
| Named verification and actual witness or complete exclusion | §§3.1–3.2, 4, 7; independently checked evidence |
| Positive scenes requiring different witness pairs | §§2.1 and 10.4 |
| Identity and successor, including disjoint rows with a witness | §3.3; replay fixtures |
| Unrestricted and few-run rows through the same raw interface | §§1, 3.4, 4; no endpoint-source substitution |
| Long disjoint runs and sole-witness singleton edits | §§3.3, 6.3, 10.4 |
| Bitmaps, charged symbolic joins, known-pair answers | §§8–9; runnable baselines |
| Derive grouping/inspection from relation and contract | §§2–3, 7 |
| A consequential source/device change | §8.3, with changed lower-bound accounting |
| Correct fallback for every explicit relation and both tasks | Fixed transform tree and bitmap join |
| Bound against arbitrary encodings on a growing family | §§5–7, including one-probe footprint/update theorem |
| Genuine growing nonidentity compatibility dependence | Off-diagonal induced matching and successor transform |
| Reviewer replacement, compatibility edit, unused rows | Executable fixtures, edit APIs, fresh-input CLI |
| Runnable loaders, scenes, independent transcripts, negative case | Complete replay and verification receipts, §10 |

No obligation in the issued request remains deferred. Claims of optimality are precisely the theorems proved above: the few-run cold-probe order, minimum run-code data footprint, one-probe named-verification footprint/update cost, compact one-run changed-cell order, and block-family search/space orders. The report does not substitute a finite layout search or an existence-only overlap for these claims.

## 12. Relationship to the supplied references

The supplied [separate-input construction at commit 4a92223](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/4a92223/docs/domain-problems/separate-inputs.md) establishes a different independent-preparation construction using polynomial signs and point/hyperplane tests. Here the primitive is a finite paired-bit probe, so information, addressable space, and changes to marks are priced directly.

The supplied [Q129 response at the same commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/4a92223/archive/docs/research/addressed/Q129.md) audits observations within a supplied finite raster/layout vocabulary. The present lower bounds range over arbitrary independent binary encodings, and the tree and rectangle structures are constructed from the relation.

The supplied [Q131 replay at commit 6ad225e](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6ad225e/docs/research/responses/pending/Q131-replay.zip) codes rank information computed from its full source tuple. That joint-source preparation is not used here: each layer's rank, OR summaries, and selectors depend on its own row only. All three supplied references were read; none is needed as an unproved premise for the new theorems.
