# Q162 resolved: derive cooperation from native laws

## Result and scope

The requested design decision has a constructive answer for an unbounded class: binary vector spaces whose additional operation is specified by a uniquely solvable system of linear equations. The source need not supply a program, dependency graph, regions, or execution order. The construction derives all of those needed for an implementation, together with exact communication certificates and an exact test for eliminating communication by a bijective binary encoding.

The principal results are:

1. A nonzero matrix coefficient identifies a native distinction that the corresponding output must resolve. The connected sets of the resulting undirected dependency graph are exactly the finest groups that can update without communication between groups.
2. On any permitted tree of contacts, a two-sweep protocol transmits exactly the rank of the appropriate cross matrix in each direction. Every correct deterministic protocol with fixed directional capacities needs at least those capacities, even if it is interactive.
3. With independently executable XOR retained, a binary affine operation admits a faithful binary encoding with independent updates if and only if its linear part is idempotent. Gaussian elimination constructs the encoding. This criterion covers arbitrary binary mark functions, not only changes of coordinates initially assumed linear.
4. Retaining independently executable AND as well restricts every nonconstant binary mark to a native coordinate, up to exchanging its labels. Consequently, recoding cannot remove any off-diagonal dependence under this continuing-use contract.
5. Preparation, transport, calculation, locating marks, writing results, decoding native queries, and persistent summaries have separate costs. A worked growing family gives explicit workload inequalities for choosing between attainable encodings.

These are exact statements for the access model below. They do not assert an optimum over arbitrary physical media, an optimum over all communication networks, or measured human performance. The proofs establish the growing claims; the accompanying executable checks exercise them on independently evaluated native inputs.

## 1. Input, interpretation, and access

### Native subject

For any positive integer (n), states are (X=\mathbb F_2^n). Addition is XOR. When required, multiplication is coordinatewise AND. The existing drawing has one binary mark at each named site (i\in\{1,\ldots,n\}), and that mark means exactly the native coordinate (x_i). Thus every assignment to the (n) marks is legal and denotes exactly one native state.

The additional native operation is supplied as

\[
Ay=Bx+c,\qquad A\text{ invertible},
\]

and means the unique state (y) satisfying this equation. Another admitted input format gives bases of complementary subspaces (U,V\le X) and requests the unique (y\in U) such that (x+y\in V). This specifies the idempotent linear subclass. Both are native specifications without an execution order.

The continuing-use contract says which operations must remain **independent at corresponding marks**. For example, retaining independent XOR means that an output mark may consult only the two corresponding operand marks when computing XOR. Keeping an operation semantically executable, while permitting a global decoding calculation, is a weaker contract and is identified separately below.

### Medium and cost units

The input includes a finite graph (G) of permitted physical contacts between sites. This graph describes access, not native dependencies. The construction selects a tree using permitted contacts. During that implementation, communication is restricted to the selected tree; other candidate contacts cannot be used as uncharged alternative routes. A site can read its own native input bit, retain received bits in temporary registers, calculate XOR or NOT, send bits along selected contacts, and write its output mark. An aligned second operand makes local XOR and AND available at each site.

One bit read, one bit write, one XOR/NOT, and one transmitted bit are separately counted. Each contact has unit transmission cost in the principal model. If a contact requires travel length (\ell_e), transport is instead charged (\ell_e) per bit, and constructing that contact is charged separately. A travelling reader's retained bits count as memory and as information transported across the corresponding boundary. Looking at a distant mark is not an uncharged communication channel.

A protocol has fixed directional bit capacities. Scheduling, silence, stopping, and contact selection cannot transmit additional free information. Scratch registers are allowed during one operation. **No state-dependent auxiliary information persists between operations in the principal model.** The finished native drawing persists; compiled instructions, routing, and the law itself also persist because they are independent of the operand. A later section explicitly changes this rule to permit a parity cache.

Old input bits remain available until the protocol has finished. A literal read-once implementation has (n\) original drawing marks, (n\) copied input bits in local temporary registers, (C\) received message bits, and (n\) output-buffer bits before publication: at most (3n+C\) operand-dependent stored bits, where (C\) is the sum of directional capacities. The copies and original marks are distinct stored records. After publication, only the (n\) native output marks remain accessible as operand-dependent state. Temporary register allocation ends; stale register values are not inputs to the next operation. Physical zeroing is unnecessary in this model. If a medium requires it, its register writes must be added. A local Boolean calculation includes storing its temporary result, and transmission includes depositing the received bit; these actions are not uncounted native-mark writes. This avoids overwriting an input before another site has used its contribution.

Direct addressing is an explicit option, not a consequence of drawing labels. With direct addressing, locating a named site is one indexed access, plus any declared motion. With labels in an unknown permutation and no directory, locating a requested site can require a linear scan.

## 2. Derive the native dependence

Elimination gives

\[
M=A^{-1}B,\qquad b=A^{-1}c,\qquad F(x)=Mx+b.
\]

For complementary bases, let (H=[U\ V]) be the matrix whose columns are the supplied basis vectors, and let (D=\operatorname{diag}(I_{\dim U},0)). Then

\[
P=HDH^{-1}.
\]

Invertibility of (H) verifies the promised unique decomposition. The meaning of each coefficient is derived: (H^{-1}x) gives the coefficients of the unique decomposition (x=u+v). No source vertex is treated as a supplied computation stage.

### Proposition 1: exact dependency witnesses and independent groups

Output (i) depends on input (j\ne i) exactly when (M_{ij}=1). In that case (x) and (x+e_j) agree at every other native mark but their output (i) values differ. If site (i) receives no distinguishing observation, its two executions are identical and one is incorrect.

For this semantic grouping question, grant joint access within each candidate group. Construct an undirected graph on the native sites, joining (i,j) when (i\ne j) and either (M_{ij}=1) or (M_{ji}=1). The vertex sets of its maximal connected subgraphs are the unique finest partition into groups whose outputs require no inputs from another group.

**Proof.** The coordinate difference is

\[
F_i(x+e_j)+F_i(x)=M_{ij}.
\]

If a group partition crosses an edge, an output in one group depends on an input in another, so independent execution fails by the displayed witness. Conversely, if no edge crosses a partition, (M) is block diagonal relative to it and each group's output is a function of that group's input. Taking maximal connected vertex sets gives the finest such partition. \(\square\)

The theorem specifies which native coordinates cannot remain semantically isolated. It does not require all coordinates in one connected set to be visible simultaneously. Physical routing can recruit additional relay sites: if the only dependency is (1\to3\) but hardware is the path (1-2-3\), the semantic group \(\{1,3\}\) still needs site 2 as a relay. The next theorem accounts for such access and routes the needed distinctions.

## 3. Derive and execute the messages

Choose any permitted spanning tree (T). Removing a tree edge gives a source-side vertex set (S) and its complement \(\bar S\). Define

\[
K_{S\to\bar S}=M[\bar S,S],
\qquad r_{S\to\bar S}=\operatorname{rank}_{\mathbb F_2}K_{S\to\bar S}.
\]

These rows refer to output coordinates on the receiving side and input coordinates on the sending side.

### Theorem 2: exact directional communication on a tree

There is a deterministic protocol computing every native output at its original site using exactly (r_{S\to\bar S}) bits across each directed tree edge. Every correct protocol in the stated fixed-capacity access model has at least that directional capacity. The upper and lower bounds hold simultaneously on all edges.

#### The distinction that must cross

Fix the receiving-side input (z\in\mathbb F_2^{\bar S}). Its required outputs are

\[
F_{\bar S}(x_S,z)=K_{S\to\bar S}x_S+M[\bar S,\bar S]z+b_{\bar S}.
\]

There are exactly (2^r) possible first summands, where (r=\operatorname{rank}K). Equivalently,

\[
u\equiv_S v
\quad\Longleftrightarrow\quad
F_{\bar S}(u,z)=F_{\bar S}(v,z)\text{ for every }z
\quad\Longleftrightarrow\quad
K(u+v)=0.
\]

Thus the distinctions are the cosets of \(\ker K\), not a list of all contributing input bits.

With receiving-side inputs fixed, that side's entire view is determined by the bits it receives. Its interactive replies are themselves determined by this view. A directional capacity (c<r) permits fewer than (2^r) received bit strings and merges two different required outputs. Hence (c\ge r). This argument allows arbitrary local computation and interaction; it excludes uncharged information in timing or message shape as stipulated in Section 1.

For an explicit witness pair, choose (d\) with (Kd\ne0). Then (u) and (u+d), with the same receiving-side input, require different receiving-side results. The executable also enumerates the distinct images of the small cross matrices to check the rank counts independently.

#### The attainable message and its meaning

Compute a row basis (R_{S\to\bar S}) of (K_{S\to\bar S}). Send

\[
m_{S\to\bar S}=R_{S\to\bar S}x_S.
\]

Every bit means a specified native linear predicate of the input on (S). Since the rows of (K) lie in the span of the rows of (R), this message determines (Kx_S), and it has exactly (r) bits.

It remains to show that a site can compute its outgoing message from permitted local information, without first acquiring all inputs on its side. Let (u\to v) be a directed edge. Apart from (u), its source side is the disjoint union of the vertex sets reached through neighbours (w\ne v). Call one such set (C). Every outgoing row, restricted to (C), belongs to

\[
\operatorname{rowspan}M[\bar C,C],
\]

because the outgoing rows are combinations of rows whose output indices lie outside (C). The already-derived message (w\to u) is a basis of exactly this row space. Therefore every outgoing bit is a computable XOR of (x_u) and received message bits. Gaussian elimination derives those local coefficients. The same argument, using row (M[u,*]), derives the local formula for output (u).

Root the tree at a centre, breaking ties by site name. First send child-to-parent messages in reverse traversal order. Then send parent-to-child messages in forward traversal order. Every required incoming message is available when an outgoing message is evaluated. Finally calculate the native output bits, publish them, and release the temporary registers. This proves correctness and availability for subsequent native operations. \(\square\)

### Choosing the cooperation and its order

For unit-cost contacts the exact objective in this theorem is

\[
C(T)=\sum_{\{S,\bar S\}\text{ from an edge of }T}
\left(r_{S\to\bar S}+r_{\bar S\to S}\right).
\]

Enumerating permitted labelled trees, evaluating their cut ranks, and retaining a minimum gives an exact choice within this class. With transport weights, use the corresponding weighted sum. This is a finite topology choice after the messages and their meanings have already been derived; it is not a search for meanings in a graphical programming language. The executable performs exhaustive topology optimization through six sites and constructs a protocol on a supplied or automatically selected permitted tree at arbitrary dimension.

A growing case admits a direct optimum. Suppose every pair of sites may contact at unit cost and the directed graph (j\to i\) for off-diagonal (M_{ij}=1) is strongly connected. Every proper cut then has nonzero cross matrices in both directions, so every tree needs at least (2(n-1)) bits. A star attains this: each leaf sends at most its one input bit, and receives at most the one bit needed for its own output. Strong connectivity makes both capacities one. The star is therefore optimal among trees, without enumerating them.

If the hardware graph is disconnected, implementation in the original marks is possible exactly when every output's dependencies lie in the same hardware connected set as that output. A nonzero cross coefficient is a concrete impossibility witness. Permitting contacts joining those sets restores the operation. Grouping sites into jointly accessible regions also restores it, but that changes the declared access resource.

## 4. Decide whether a different binary code removes cooperation

The independent-code baseline is exact. For a finite subject (X), a mark (h:X\to A) supports independent execution of a native (k)-ary operation (f) precisely when

\[
h(x_i)=h(y_i)\ (1\le i\le k)
\quad\Longrightarrow\quad
h(f(x_1,\ldots,x_k))=h(f(y_1,\ldots,y_k)).
\]

Then the local table is well defined on mark values. A family of such marks gives a faithful code precisely when their equality relations jointly separate states. On a general finite input, partitions and separating families can be enumerated. The following result replaces that enumeration by linear algebra for the growing class.

### Theorem 3: complete binary recoding test

Let (F(x)=Mx+b\) on \(\mathbb F_2^n\).

**Retain independent XOR.** A faithful code into (n) binary marks making both XOR and (F) independent exists if and only if

\[
M^2=M.
\]

**Retain independent XOR and AND.** Such a code exists if and only if (M) is diagonal in the native coordinates. More generally, the only permitted binary marks are native coordinates with possibly exchanged labels, so changing the code cannot eliminate an off-diagonal coefficient.

#### Proof covering arbitrary mark functions

For a binary mark (h) compatible with XOR, the equality relation of its values is an additive congruence. Its class at zero is an index-two subgroup, hence a hyperplane. Exchanging the two labels if necessary gives

\[
h(x)=\ell x
\]

for a nonzero linear functional \(\ell\). Compatibility with (F) says that (\ker\ell\) is invariant under (M), equivalently

\[
\ell M=0\quad\text{or}\quad\ell M=\ell.
\]

A faithful (n)-mark code supplies a basis of such functionals. In those coordinates (M) is diagonal with entries zero or one, so (M^2=M). Conversely, if (M^2=M), then

\[
X=\operatorname{im}M\oplus\ker M.
\]

Elimination computes bases for these two subspaces. Put them in the columns of (H). The code (z=H^{-1}x) is bijective and the operation is

\[
z'=Dz+H^{-1}b,
\]

an independent unary table at each binary mark. XOR remains independent because the encoding is linear. The affine constant adds no communication requirement.

Now retain AND. Suppose \(\ell\) uses two distinct native coordinates (j,k). The two operand pairs ((e_j,e_j)) and ((e_j,e_k)) give identical inputs to this binary mark, but their AND results have mark values one and zero. Thus such a mark is impossible. A nonconstant compatible mark uses exactly one native coordinate. Faithfulness of (n) binary marks forces a permutation of the coordinates, with possible individual label exchanges. Therefore (F) is independent exactly when its native matrix is diagonal. \(\square\)

The proof also rules out repairing a non-idempotent (M) by adding more XOR-compatible independent binary marks: their linear functionals still must span the dual space. Additional state-dependent caches updated by communication are a different resource. A joint mark with (2^k) distinguishable states can instead encode a (k)-dimensional group, but observing or updating that mark is not a one-bit primitive in the stated medium.

Algebraic existence does not make conversion of an existing drawing free or bypass inaccessible inputs. On connected hardware, run Theorem 2 once with matrix (H^{-1}\) to convert the current native marks to the new code, charging that protocol's traffic and arithmetic. Run it with (H\) when full native decoding is required. On disconnected hardware, a nonlocal encoder may itself be impossible to load: idempotence alone does not solve that access obstruction. If (M\) respects all hardware blocks, derive a basis separately within each block; otherwise temporary access across the obstructed boundary, or an already encoded input supplied externally, is an additional resource that must be declared.

Changing native names transports the operations and their compatible partitions by the same bijection. It changes none of these existence conclusions.

## 5. The four-panel discriminator

The four native states are ((r,c)\in\{0,1\}^2), with

\[
(r,c)\mathbin{\ast}(s,d)=(r,d).
\]

The seven nonconstant binary partitions reduce to exactly the row and column partitions when compatibility with \(\ast\) is imposed. This can also be proved without enumeration. The other five partitions either have a singleton class, whose nontrivial complementary class cannot respect both operand positions, or are the diagonal partition, for which ((0,0)\sim(1,1)) but combining either with ((0,0)) yields inequivalent outputs.

More explicitly for a singleton partition: a singleton (a=(r,c)) is equivalent to no other state. Its complementary class includes ((r,1-c)), ((1-r,c)), and ((1-r,1-c)). The first two are equivalent; combining each on the right with the fixed left operand ((r,c)) gives respectively ((r,1-c)) and (a), which are inequivalent. Thus the partition is invalid.

For

\[
A(r,c)=(r\oplus c,1-c),
\]

states (00) and (01) agree in the row mark but their new row marks are respectively zero and one. Reading the old column resolves the ambiguity. The repair sends the old column bit to the row operation, writes (r'=r\oplus c), and writes (c'=1-c). The column must be read before it is overwritten, or its old value must be retained temporarily. One communicated bit is necessary and sufficient.

For the changed law

\[
A_0(r,c)=(1-r,1-c),
\]

each mark updates independently. Both laws preserve all four native states, but they have different cooperation requirements.

| Native panel | (A) output | (A_0) output |
|---|---|---|
| (00) | (01) | (11) |
| (01) | (10) | (10) |
| (10) | (11) | (01) |
| (11) | (00) | (00) |

![The same native row reading requires different new rows under advance](figures/four-panel.png)

No faithful two-binary-mark recoding retaining independent combine can remove the first obstruction, because its marks must be the row and column partitions. Even dropping combine does not help this particular advance: (A) is a four-cycle, whereas a bijective independent unary map on two binary marks has order at most two. The additional resource may be one cross-read, one bit of carried state, or a jointly operated four-state mark. Renaming the four panels changes neither conclusion.

## 6. A source that supplies no dependencies or stages

Use six native bits and specify only

\[
\begin{aligned}
U&=\operatorname{span}(011010,000101,101100),\\
V&=\operatorname{span}(111001,001110,101111).
\end{aligned}
\]

Define (P(x)) by the unique decomposition condition (P(x)\in U\) and (x+P(x)\in V\). Bit strings list coordinates from left to right; they are not binary numerals.

Elimination derives

\[
M=\begin{pmatrix}
1&1&1&1&0&1\\
1&0&0&1&1&1\\
0&1&1&0&1&0\\
1&0&0&0&0&1\\
1&0&0&1&1&1\\
0&1&1&1&0&0
\end{pmatrix}.
\]

The discovered dependency graph has the directed cycle

\[
1\to5\to3\to6\to4\to2\to1.
\]

Consequently, any tree with unit-cost contacts requires at least ten transmitted bits. The star centred at site 1 attains ten. Exhaustive enumeration of all 1,296 labelled trees independently finds minimum ten and 29 minimizing trees. A path restricted to neighbouring native sites requires sixteen. Its successive undirected edge costs are (2,4,4,4,2).

Changing the access price changes the selected layout. If contact (i,j\) costs (|i-j|\) per transmitted bit, the star centred at site 1 costs thirty. Exhaustive search gives minimum transport cost sixteen, attained by four trees. The lexicographically selected tree has edges ((1,2),(2,3),(3,4),(4,5),(4,6)\): it transmits fourteen bits, two of them across its length-two edge. The adjacent path also has transport cost sixteen. The native source is unchanged.

On the star, sites (2,\ldots,6) first send their native bits to site 1. Site 1 then sends, in site order,

\[
\begin{array}{c|c}
\text{recipient}&\text{native meaning of returned bit}\\\hline
2&x_1+x_4+x_5+x_6\\
3&x_2+x_5\\
4&x_1+x_6\\
5&x_1+x_4+x_6\\
6&x_2+x_3+x_4
\end{array}
\]

Sites 3 and 5 XOR the returned bit with their old native bit. Sites 2, 4, and 6 write the returned bit directly. Site 1 writes (x_1+x_2+x_3+x_4+x_6). These local instructions use fifteen XORs in the supplied unoptimized circuit, six input reads, ten transmitted bits, and six output writes. The fifteen-XOR count is not asserted minimal; it is the cost of the actual generated circuit.

![Actual input, messages, and native output on the selected contact tree](figures/six-site-protocol.png)

### A boundary whose necessary distinctions are visibly compressed

For the cut (L=\{1,2,3\}\), (R=\{4,5,6\}\), elimination derives

\[
L\to R:(a,d)=(x_1,x_2+x_3),\qquad
R\to L:(p,q)=(x_4+x_6,x_5).
\]

The outputs are

\[
(a+d+p,\ a+p+q,\ d+q,\ a+x_6,\ a+p+q,\ d+x_4).
\]

Both cross matrices have rank two. Four bits are necessary and sufficient **across this boundary when each side may jointly read its three marks**. Internal access on each side is additional. In the single-site path implementation, these are precisely the middle edge's two messages; the other edges account for the rest of its sixteen-bit cost. This four-bit boundary cost must not be confused with the full six-site communication cost.

![Four necessary boundary bits with the native input and output shown](figures/six-site-cut.png)

### Native transcript, including continuing uses

Let (H=[U\ V]\) and display the alternate coefficient code (z=H^{-1}x\) alongside each native state. The original native marks execute every step below, including AND, without conversion. The second column of values, transcript, and reader comparison views are audit evidence, not additional free state available to the costed protocols. A deployment retaining both native and coefficient arrays must charge both arrays and their maintenance.

| Step | Native action | Native state (x) | Coefficient code (z) |
|---|---|---|---|
| 0 | Initial input | `101101` | `100110` |
| 1 | Project | `011010` | `100000` |
| 2 | XOR operand `011101` | `000111` | `110111` |
| 3 | Project | `011111` | `110000` |
| 4 | AND operand `110011` | `010011` | `010101` |
| 5 | Project | `000101` | `010000` |

The three projection calls have boundary messages respectively ((11;00)\), ((00;01)\), and ((01;11)\). Their native decomposition certificates are

\[
\begin{aligned}
101101&=011010+110111,\\
000111&=011111+011000,\\
010011&=000101+010110.
\end{aligned}
\]

In each equation the first summand belongs to (U\) and the second to (V\); the supplied data records the basis coefficients. Thus every projected answer is justified in native terms, independently of the derived circuit.

Under the weaker contract retaining independent XOR alone, the coefficient code is viable: projection just clears its final three marks. The XOR operand `011101` has code `010111`, and the AND operand `110011` has code `111000`. If operands arrive as native bits rather than already encoded drawings, computing these codes is a separate load conversion; a dense encoder costs (O(n^2)\) arithmetic per unfamiliar operand. The displayed transcript executes on the native drawing and does not assume free converted inputs.

Under the original contract retaining independent AND, no binary recoding can make projection independent. For a visible failure of the displayed candidate, the coefficient codes of the operands at step 4 are `110000` and `111000`. Their coordinatewise AND is `110000`, whereas the code of the native AND result is `010101`. Theorem 3 rules out every alternative local table and binary recoding as well.

Changing the native law on the same 64 states to the coordinate projection (D=\operatorname{diag}(1,1,1,0,0,0)\) makes every off-diagonal coefficient zero. The compiler then derives no communication, while retaining the original independent XOR and AND. The rank, image dimension, and number of native states alone therefore do not determine the needed cooperation.

## 7. Growing cases and the cost of changing coordinates

### Dense dependence, one parity per boundary direction

Let (n=2m\), where (m\ge2\) is even, and let (J\) be the (n\times n\) all-ones matrix. Give the source complementary bases as the first and last (m\) columns of

\[
H=I+J.
\]

Because (J^2=nJ=0\) over \(\mathbb F_2\), (H^{-1}=H\). Deriving the projection gives

\[
P(a,b)=\left(a+\left(\bigoplus_i b_i\right)\mathbf1,
\left(\bigoplus_i a_i\right)\mathbf1\right).
\]

There are exactly (m^2\) off-diagonal dependencies in each direction across the displayed half split. Each cross matrix nevertheless has rank one. Therefore one parity bit in each direction is sufficient and necessary across that boundary, with the two regions' internal calculations charged separately. Under single-bit sites the dependency graph is strongly connected, so the full optimum among unit-cost trees is (2(n-1)\), not two.

The bijection (z=Hx\) makes projection a local clearing of the final (m\) code marks and preserves independent XOR. But

\[
x_i=\bigoplus_{j\ne i}z_j.
\]

Without a cache, reading one specified native coordinate requires exactly (n-1\) code probes: flipping any unread relevant bit changes the answer. A native toggle at site (i\) changes exactly (n-1\) code marks. Thus constant communication across a region boundary, independent code updates, and cheap native editing are three distinct properties. Keeping independent AND forbids this change of code altogether.

### One code write with a whole-figure native reading

For every (n\ge2\), specify

\[
U=\{x:\bigoplus_{i=1}^n x_i=0\},\qquad V=\operatorname{span}(e_1).
\]

The native projection is derived as

\[
P(x)=\left(\bigoplus_{i=2}^n x_i,x_2,\ldots,x_n\right).
\]

Choose the bijective code

\[
z_1=\bigoplus_i x_i,\qquad z_i=x_i\ (i\ge2).
\]

Projection clears only (z_1\). However (x_1=\bigoplus_i z_i\), so a native (x_1\) query on an arbitrary legal encoded state needs all (n\) code probes. Even immediately after projection, when (z_1=0\) is known, the (n-1\) tail marks must be read. This is a decoding lower bound for this specific bijection, not for every viable eigenbasis.

For this workload comparison, fix a directly indexed single-reader medium: a probe returns a selected bit at unit cost, positional travel has zero cost, and the reader may keep a constant number of temporary bits during one call. This is a different priced access model from a tree of local stations, and it is held fixed across all the encodings in this comparison. For one existing state, initial conversion takes (n\) native reads and one write. The following bit-access counts exclude XOR costs, which are recorded separately in `examples.json`. Nonzero travel prices or distributed conversion costs must be added before applying the inequality in another medium.

| Action | Original native marks | This parity code |
|---|---:|---:|
| Projection | (n-1\) reads + 1 write | 1 write |
| Read native (x_1\) | 1 read | (n\) reads |
| Toggle native (x_i\), (i\ge2\) | 1 read + 1 write | 2 reads + 2 writes |

For (a\) projection calls, (q\) native (x_1\) queries, and (u\) addressed tail toggles, these specified implementations cost

\[
C_{\rm native}=na+q+2u,
\qquad
C_z=n+1+a+nq+4u.
\]

The parity code is cheaper exactly when

\[
(n-1)(a-q)>n+1+2u.
\]

These are fresh-call kernel costs under the declared stateless interface: a call receives neither the previous request nor a promise that the input belongs to a previous operation's image. Known redundant idempotent calls are removed before counting. Request history, persistent summaries, or offline sequence fusion can change the costs. For example, a whole-sequence compiler may simplify projection–tail-toggle–projection by remembering the first projection's invariant. No minimum cost over such sequence compilers is claimed.

The choice of eigenbasis also matters. For (n\ge3\), the viable code

\[
w_1=\bigoplus_i x_i,\quad w_2=\bigoplus_{i=2}^n x_i,
\quad w_i=x_i\ (i\ge3)
\]

still clears one mark for projection but reads (x_1=w_1+w_2\) in two probes. It transfers the long decoding calculation to (x_2=w_2+w_3+\cdots+w_n\). Write (u=u_2+u_{\ge3}\) for toggles at site 2 and at later sites. Its exact bit-access cost is

\[
C_w=n+2+a+2q+4u_2+6u_{\ge3}.
\]

Thus (w\) beats (z\) exactly when ((n-2)q>1+2u_{\ge3}\). The construction can compare these concrete choices with the native code; it does not declare an arbitrary eigenbasis optimal for every workload. For example, at (n=8\), (a=11\), (q=2\), (u_2=0\), (u_{\ge3}=10\), the costs are (110,76,85\): the first parity code wins among these three implementations. With the same (n,a,u\) and (q=20\), the costs are (128,220,121\): the second eigenbasis wins. A projection followed by ten toggle–projection pairs realizes these nonredundant update counts. These counts compare the stated separate-call kernels, not an offline optimizer that fuses operations using remembered provenance.

The workload also determines which tail coordinate to replace with a parity reading. Put the tail-parity mark at site (k\ge2\), retaining the other tail marks. If (q_i\) counts native coordinate queries and (u_i\) counts native toggles, choose (k\) minimizing ((n-2)q_k-2u_k\). Relative to the first parity code, this choice changes access cost by

\[
1-(n-2)q_1+(n-2)q_k+2\left(\sum_{i=2}^n u_i-u_k\right).
\]

This is an exact optimum within this explicit (n-1\)-candidate family, including the cost of the extra conversion write.

### Persistent information changes the decision

If one extra persistent native summary is permitted, keep

\[
s=\bigoplus_{i=2}^n x_i.
\]

Initialize it using (n-1\) reads, (n-2\) XORs, and one extra stored bit. Projection now reads (s\) and writes (x_1\). Every tail toggle must also toggle (s\); a full replacement must recompute it. Native AND requires computing the parity of its resulting tail to maintain this cache. Its maintenance cannot be called independent AND on all stored marks.

The principal no-cache theorem and the cache-assisted algorithm answer different resource questions. Allowing the summary restores a cheap original-code projection, at the stated storage and maintenance costs.

## 8. Full operational accounting and baselines

### Preparation and resident state

The native matrices or complementary bases use (O(n^2)\) bits. Ordinary bit-level elimination derives (M,b\) and an idempotent recoding in (O(n^3)\) Boolean arithmetic operations. A straightforward tree compiler uses (O(n^4)\) preparation work and (O(n^3)\) static coefficient bits: there are (O(n)\) directed messages, each with at most (n\) bits, each expressed using at most (n\) available linear values. Actual message capacities and coefficient counts are output with the protocol.

Exhaustive topology optimization adds one such evaluation for each permitted labelled tree; the complete graph has the (n^{n-2}\) Prüfer sequences enumerated by the supplied code for (n\ge2\). The direct strongly-connected-support criterion avoids that search when applicable. Installation and any motion of wires or marks are additional physical costs; if different trees have different costs of installation, minimum transmitted bits alone is not a complete workload objective.

A protocol evaluation uses its reported local XOR count, reads each native input once into its allowed local temporary state, transmits (C(T)\) bits, and writes (n\) native outputs in the generic full-output implementation. The generic compiler does not promise minimum local arithmetic. A handwritten sparse specialization may avoid unchanged writes, as in the hyperplane example. Reading one native result bit then costs one probe in the original code; printing the full native state costs (n\) probes or output symbols.

### Finding an affected mark is distinct from changing it

If a request supplies site index (i\) and a direct index is available, locating the mark is charged one indexed access plus declared travel. If the native labels are displayed in an unknown permutation, inspecting fewer than (n-1\) labels can leave two possible locations for the requested label. Thus a single write can need a linear locating pass. An explicit directory of (n\) addresses uses (n\lceil\log_2 n\rceil\) address bits, in addition to label storage, construction, and updates when positions change.

Likewise, knowing that exactly one mark changed between two unindexed drawings does not supply its address. A comparison procedure can leave two possible change locations until a linear number of marks has been inspected. No cost claim here equates Hamming distance one with constant-time discovery.

### Comparison table

| Method | Preparation and storage | Operation and interpretation | Retained uses |
|---|---|---|---|
| Ordinary native solve | Eliminate (A\) once, (O(n^3)\) work; retain (O(n^2)\) bits | Dense (Mx+b\) uses (O(n^2)\) arithmetic, plus input acquisition and output placement | Native coordinates remain immediately readable; independent XOR/AND remain available |
| Derived native-mark tree | Derive cut bases/local coefficients; topology selection and physical contacts charged | Exactly the proved tree capacities; all local arithmetic counted; result is the native drawing | Original independent XOR/AND are unchanged |
| Idempotent eigen-coordinate code | Elimination and initial encode; (O(n^2)\) static coefficients and (n\) state bits | Independent update; native query (i\) uses the nonzero entries of row (i\) of the decoder; native edits use columns of the encoder | XOR stays independent; AND needs decode–AND–encode unless the code is a native coordinate permutation |
| Dictionary storing every whole answer | (n2^n\) answer bits for a unary law, plus addressing; compute all entries | Read an (n\)-bit key, access the entry, deliver (n\) output bits to their sites | Other operations need their own algorithms or tables; a binary whole-answer table has (n4^n\) result bits |
| Live cache ((x,F(x))\) | (n\) redundant state bits; initial evaluation | Reading the cached answer still requires delivery to the output sites; the cache must be refreshed after every relevant native use | For linear (F\), XOR updates both arrays locally; AND generally requires recomputation |
| Search in a fixed graphical instruction language | Enumerate bounded encodings and programs, then check all legal inputs | Can rediscover a feasible implementation; costs depend on the chosen instruction set and bounds | Must enforce every retained operation and state invariant during verification |

The ordinary symbolic implementation can execute exactly the same compiled tree protocol and match its costs under the same access. The contribution is a derivation of interpreted cooperation, witnesses, and code feasibility. No speed advantage follows merely from drawing the protocol.

A whole-answer dictionary is a valid finite baseline, but the rank construction stores linear predicates and coefficients rather than an answer for every state. A live answer cache is also valid when permitted; it moves work to initialization and maintenance. For an idempotent projection, after publishing (y=P(x)\), the next projection cache is (P(y)=y\), but intervening native uses still have to maintain the promised cache invariant.

### Relation to the four supplied precedents

[Q119](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q119.md) already supplies complete bounded search after a graphical instruction language and resource bounds are fixed. The present rank certificates rule out smaller directional capacities regardless of the local program, while Theorem 3 decides all binary recodings preserving the specified local uses.

[Q138](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q138.md) already derives all-exterior residual classes and hierarchies from a finite function table. Residual equality alone is therefore not the new result here. The additional result is its polynomial linear realization as bidirectional messages delivering distributed native outputs, its exact capacity lower bound, and its interaction with all allowed binary recodings and continuing native operations.

[Q150](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q150.md) derives predicates and ruler arrangements under a supplied threshold convention. Here the existing mark meaning is fixed, and the new decision concerns cooperative action or a proved change of code.

The [source-interventions engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/tools/engines/source_interventions/README.md) receives named stages and an ordered dependency-width promise. The complementary-subspace and implicit-equation inputs here supply neither: elimination discovers output dependencies, and the selected physical tree determines the execution order. Native coordinate edits are explicitly re-costed after a basis change.

## 9. Executable evidence and closure

The package includes a general standard-library implementation, independent small finite audits, independent native decomposition checks, native transcripts, figures, and a local interactive reader. The Python engine's bit indices are zero-based; displayed mathematical indices are one-based. Both use left-to-right coordinate strings, never integer numeral order.

Run the commands in `README.md`. `derive.py` constructs protocols and recodings from supplied native data. Its verifier compares tree outputs with a separate elimination implementation and, for the six-bit example, with enumeration of the defining subspaces. `independent_audit.py` separately checks the small partitions, arbitrary bijective encodings, and label-renaming invariance. `examples_verify.py` checks the growing examples directly. Counts and full transcripts are recorded in the JSON files.

The verified evidence includes all 64 six-bit operands on three contact trees; all 4,096 ordered six-bit operand pairs for the retained operations in the independent example checker; 1,008 implicit-system checks through dimension 32; all 1,296 six-site labelled trees; every three-bit bijective code (40,320 candidates); all normalized nonconstant binary marks through native dimension four; and every state in the dense examples at dimensions 4, 8, and 12. The reader's actual JavaScript passes 384 native-result checks, 3,840 message-meaning checks, and the interactive operation sequence in a DOM harness. Static figures were inspected. Browser-layout validation could not be run because the browser executable was unavailable and its download was blocked; no browser-layout result is claimed. These finite checks support the implementation. They do not replace the proofs for arbitrary dimension.

| Request obligation | Resolution |
|---|---|
| Derive cooperation from native need | Propositions 1–2 derive support, cut distinctions, messages, local formulas, and order from implicit equations |
| Operational reason for the cooperation | Exact directional capacity lower bounds; direct star optimum when support is strongly connected |
| Compare an original-code repair with recoding | Theorems 2–3, the six-bit example, and the workload comparisons |
| Recognize equivalent encodings that remove cooperation | The idempotence test and computed image/kernel basis |
| Prove when retained uses block the change | Complete XOR/AND-compatible binary mark classification |
| Show what restores an impossible operation | Cross-read, carried bits, permitted contacts, joint larger-alphabet mark, or explicitly maintained cache |
| Small separating diagnostic | Four-panel transitions, conflicting row readings, one-bit repair, changed law, and all renamings |
| Growing source without supplied stages | Arbitrary uniquely solvable binary linear systems and complementary-subspace projections |
| Changed law or continuing use on common states | Six-bit (P\) versus native diagonal projection; XOR-only versus XOR-and-AND contracts |
| Figures, unfamiliar operands, and repeated native uses | Actual diagrams, six-step native transcript, and interactive reader |
| Complete cost account and baselines | Sections 7–8 distinguish preparation, storage, calculation, contact, location, publication, decoding, and maintenance |
| A consequential decision beyond the small example | Ten-bit star versus sixteen-bit path; recoding permitted or forbidden; exact workload comparisons on the hyperplane family |

The requested issues are settled for the stated growing class and declared access. General optimization over other media or unrelated nonlinear subjects is outside that stated theorem, rather than an unresolved premise used by the construction.
