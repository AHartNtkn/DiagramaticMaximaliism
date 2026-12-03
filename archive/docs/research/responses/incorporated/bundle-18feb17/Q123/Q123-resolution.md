# Q123 resolution — Deriving a compositional graphical calculus from scalar tables

## 1. Result and exact scope

**The request has a constructive positive answer for matrices over finite commutative semirings.** The input consists of the scalar tables, their zero and unit, and the specified meanings of matrix composition and block sum. It supplies neither graphical generators nor candidate equations.

A fixed design policy derives a finite graphical signature and a finite complete equational calculus. The policy is the same for every input semiring. Its bounds are:

- A generator has at most **three ports in total**.
- A rule has at most **six generator vertices across its two sides**.
- A rule has at most **three input ports and three output ports**.

The resulting calculus is sound and complete for matrices of **every finite rectangular shape** and diagrams of **unbounded size**. An equality proved for an open diagram remains valid after every well-typed insertion into an acyclic surrounding diagram. A second, equivalent weighted-graph notation supplies terminating local normalization and executable replay certificates.

These are different finiteness assertions: the first calculus has finitely many bounded patterns; the efficient notation also admits a derived vertex-elimination rule whose inspected star can have unbounded degree. We do not conflate them.

The underlying presentation of semiring matrices is established mathematics: Wadsley and Woods characterize these matrices using bicommutative bimonoids and coefficient actions; their Corollaries 6 and 7 give exactly the Boolean and XOR distinction in the request. The construction below adds an explicit bounded synthesis policy, a self-contained completeness argument, and executable local checks. No novelty claim is made for the matrix presentation or those two examples. [R1]

## 2. The input, judgments, and substitution

### 2.1 Effective input class

An input is a nonempty finite set of scalar names $R$, tables

\[
+ ,\cdot:R\times R\longrightarrow R,
\qquad 0,1\in R,
\]

satisfying the commutative-semiring equations. The builder checks closure, the two identities, associativity of both operations, commutativity of both operations, distributivity, and absorption by zero. Checking all required pairs and triples terminates. Invalid input is rejected with a failed check; the theorem does not promise a replacement calculus for an arbitrary invalid table.

The designated subject has interfaces $n\in\mathbb N$, including $0$, and maps

\[
\operatorname{Mat}_R(n,m)=R^{m\times n}.
\]

The first index of $a_{ji}$ is the **output coordinate**, and the second is the **input coordinate**. On a column $x\in R^n$, a matrix acts by

\[
(Ax)_j=\sum_{i=1}^{n}a_{ji}x_i.
\]

For $A:n\to m$ and $B:m\to p$,

\[
(B\circ A)_{ki}=\sum_{j=1}^{m}b_{kj}a_{ji}.
\]

The parallel assembly operation is block sum $A\oplus B$. Its interface is the concatenation of the two ordered coordinate lists. Empty sums are zero. A map $0\to m$ produces the zero vector; it cannot produce an arbitrary constant vector.

The source expressions are literal finite matrices, identities, permutations, sequential composition, and block sum. The judgments are equalities of parallel expressions. Their meaning is equality of all matrix entries, equivalently equality of their functions on every $x\in R^n$: testing the standard basis vectors recovers each column when $n>0$, and for $n=0$ there is only one matrix of each output width.

### 2.2 Two kinds of substitution

**Data substitution:** an input coordinate receives an arbitrary element of $R$. Every asserted equality must hold for all assignments to the open input coordinates.

**Diagram substitution:** a hole declared $p\to q$ may receive any diagram with exactly that ordered interface. Its denotation is substituted for that matrix argument of the surrounding expression. Several holes may receive the same diagram; the proof of soundness applies to each insertion.

Changing the scalar tables is a change of subject, not an admissible substitution within one compiled language. The builder must be rerun for the new tables.

The fragment is **linear in the boundary data**. A fixed $a\in R$ may act as $x\mapsto ax$. The binary function $(x,y)\mapsto xy$ is not a matrix gate. This restriction is essential to the completeness theorem and to its compatibility with the finite-model obstruction in the request.

## 3. Deriving the generators and the drawing grammar

### 3.1 The fixed policy

The designer chooses ordered coordinate wires, directed acyclic port graphs, freely crossing wires, a generator budget of three ports, and the rule bounds in §1. These choices are public policy, not information inferred uniquely from the subject.

For every pair $p,q\geq0$ with

\[
1\leq p+q\leq3,
\]

the builder enumerates **every** $q\times p$ matrix $A$ over the supplied scalar set. It emits one vertex mark $g_A:p\to q$, with $p$ ordered input ports and $q$ ordered output ports, interpreted as $A$. The mark can be printed with its coefficient tuple; no subject-specific icon recognition is required.

If $r=|R|$, the number of generated marks is

\[
|\Gamma_R|=6+r+2r^2.
\]

The six marks with an empty side are the unique maps $0\leftrightarrow k$, for $k=1,2,3$. The remaining marks are the $r$ unary coefficient actions and the $2r^2$ rows and columns of length two. This enumeration receives no privileged copy, addition, deletion, or zero marks.

The following names are assigned **after enumeration**, for explaining the output:

\[
\begin{aligned}
\mu&=g_{(1\;1)}:2\to1,&
\delta&=g_{(1,1)^T}:1\to2,\\
\eta&=g_{1\times0}:0\to1,&
\epsilon&=g_{0\times1}:1\to0,\\
[a]&=g_{(a)}:1\to1.
\end{aligned}
\]

Here $[a]$ is a **coefficient action**, not a monoidal scalar $0\to0$. There is only one $0\to0$ matrix.

### 3.2 Exact raw diagrams

A raw diagram $n\to m$ is specified by:

1. Ordered external input and output ports.
2. Finitely many vertices labelled by marks in \(\Gamma_R\), each retaining the ordered ports of its label.
3. A bijection from all source ports—external inputs and vertex outputs—to all target ports—vertex inputs and external outputs.
4. Acyclicity of the resulting directed graph of vertices.

Each wire is one matched source–target pair. A wire neither branches nor merges except at a labelled vertex. Crossing strokes are not vertices. Port order is part of the data.

Sequential assembly glues the matching external ports and splices the incident wires. The gluing seam creates no generator vertex. Parallel assembly takes disjoint vertex and wire sets and concatenates the external port orders. The identity on $n$ connects input $i$ directly to output $i$; a permutation connects them according to that permutation.

### 3.3 Interchangeability without a proof step

Two drawings are the same raw diagram precisely when a graph isomorphism preserves the ordered external ports, every vertex label, every vertex's port order, and every wire incidence. Vertex identifiers, drawing positions, and the order in which independent vertices were listed are irrelevant.

Thus composition associativity, identity-wire removal, the associativity and unit of parallel assembly, and interchange are already respected by the graph data. For example,

\[
(B\oplus D)\circ(A\oplus C)
\quad\text{and}\quad
(B\circ A)\oplus(D\circ C)
\]

have the same wire incidence after gluing. In contrast, interchanging the two input ports of a \(\mu\)-vertex is not automatically graph identity; it requires a derived rule. No Boolean idempotence or XOR cancellation is hidden in the drawing equivalence.

## 4. Deriving the finite local equations

### 4.1 The rule catalogue is computed from tables

The builder enumerates every pair of parallel raw diagrams \(L,R:n\to m\) satisfying

\[
0\leq n,m\leq3,
\qquad |V(L)|+|V(R)|\leq6.
\]

It retains the equation \(L=R\) exactly when the two small matrices computed from the supplied tables agree. Call this finite set \(\mathcal E_R\).

No proposed equation list is an input. In particular, the builder is never offered \(\mu\delta=1\) and \(\mu\delta=0\) as two candidates from which it must choose.

**Why this enumeration is finite and effective.** Choose a topological numbering for at most six labelled vertices. For each choice, enumerate all bijections between its finite source and target port lists, retaining those whose internal wires respect the numbering. Every acyclic diagram admits such a numbering. Duplicates from different numberings may be removed by finite graph-isomorphism tests, or simply retained. Pair diagrams with the same boundary and the specified joint vertex budget.

To compute a small diagram's matrix, assign the $i$-th standard basis coefficient vector to input wire $i$. At a $g_A:p\to q$ vertex, replace the $p$ incoming coefficient vectors by their $q$ prescribed linear combinations. Read the vectors at the output ports. Only the scalar tables are consulted.

A finite catalogue need not be printed in full. The builder may output the generated signature together with the exact predicate

\[
\operatorname{Licensed}(L,R)
\iff
\text{same boundary, stated bounds, well formed, and equal small matrices}.
\]

This is an exact membership test for the finite catalogue, not a semantic oracle for unbounded diagrams. A patch has at most six vertices and twelve wires. Because every generator satisfies $pq\leq2$ and the input width is at most three, the two sides together require at most 36 scalar multiplications and 36 scalar additions under the coefficient-vector evaluator. These bounds concern validation of a proposed local rule, not locating a match in a large drawing.

### 4.2 Applying a rule safely

A certificate supplies the two bounded patches and a typed surrounding-context witness with one hole. Splicing either patch into that hole must recover the claimed before/after graphs, up to the drawing equivalence in §3.3. This checks the interface, all connections across the cut, and preservation of the remaining graph.

An arbitrary selected set of vertices is not necessarily a replaceable patch: a path can leave the selected vertices and later return. Use the explicit context witness, or check that contracting the selected region to its typed hole is acyclic. Merely checking that the selected vertices are connected is insufficient.

For every application the reader checks:

| Check | Inspected data |
|---|---|
| The rule is licensed | The two bounded port graphs, their scalar labels, and the scalar tables |
| The interface fits | Ordered input/output ports and the context's hole type |
| No connection is lost or added outside the replacement | Wire incidences at the cut and the context witness |
| The result remains admissible | The witnessed acyclic context and the acyclic inserted patch |

Reflexivity, reversing a recorded step, and concatenating derivations give the remaining equational inference rules.

## 5. Why the bounded catalogue is sufficient

This section proves completeness; it does not give the builder an input rule list. We identify a sufficient set of equations that its bounded semantic enumeration necessarily retains.

Write composition right-to-left, and let \(\sigma:2\to2\) exchange two wires. Wires and permutations count as zero generator vertices.

### 5.1 Equations necessarily discovered

The following equations have equal matrices and satisfy the bounds:

| Family | Equations |
|---|---|
| Addition | \(\mu(\mu\oplus1)=\mu(1\oplus\mu)\), \(\mu(\eta\oplus1)=1=\mu(1\oplus\eta)\), \(\mu\sigma=\mu\) |
| Copying | \((\delta\oplus1)\delta=(1\oplus\delta)\delta\), \((\epsilon\oplus1)\delta=1=(1\oplus\epsilon)\delta\), \(\sigma\delta=\delta\) |
| Copy–addition interaction | \(\delta\mu=(\mu\oplus\mu)(1\oplus\sigma\oplus1)(\delta\oplus\delta)\) |
| Empty-interface interaction | \(\delta\eta=\eta\oplus\eta\), \(\epsilon\mu=\epsilon\oplus\epsilon\), \(\epsilon\eta=1_0\) |
| Coefficient identities | \([1]=1_1\), \([0]=\eta\epsilon\) |
| Table multiplication | \([b][a]=[ba]\) |
| Table addition | \(\mu([a]\oplus[b])\delta=[a+b]\) |
| Coefficients and addition | \([a]\mu=\mu([a]\oplus[a])\), \([a]\eta=\eta\) |
| Coefficients and copying | \(\delta[a]=([a]\oplus[a])\delta\), \(\epsilon[a]=\epsilon\) |

For example, each side of the interaction equation sends \((x,y)\) to \((x+y,x+y)\). The coefficient/addition equation is precisely distributivity. The table-addition equation sends \(x\) to \((a+b)x\). These verifications require only the checked semiring equations or the displayed table entries.

The largest joint vertex count is six, attained by the interaction equation: two vertices on its left and four on its right. Associativity has boundary \(3\to1\), its dual has \(1\to3\), and the interaction equation has \(2\to2\). This explains why the **rule** bound is three ports on each side of the interface, rather than three ports in total.

### 5.2 Every extra generated mark has a discovered expansion

The remaining marks have the following expansions:

\[
\begin{aligned}
g_{(a\;b)}&=\mu([a]\oplus[b]),\\
g_{(a,b)^T}&=([a]\oplus[b])\delta,\\
g_{k\times0}&=\eta^{\oplus k},\\
g_{0\times k}&=\epsilon^{\oplus k}\qquad(1\leq k\leq3).
\end{aligned}
\]

Each expansion has at most three vertices; adding its one-vertex left side gives at most four. Unary marks already are coefficient actions. Consequently every generated mark can be replaced by addition, copying, the two empty-interface maps, and coefficient actions, using an equation actually retained by the algorithm.

## 6. Soundness, contexts, and complete expressivity

Let \(\llbracket D\rrbracket\) be the matrix obtained by the port-graph evaluator. Topological evaluation is independent of the selected topological numbering: independent vertices read different target ports, and changing their evaluation order changes no coefficient vector. Associativity and distributivity prove

\[
\llbracket E\circ D\rrbracket
=\llbracket E\rrbracket\llbracket D\rrbracket,
\qquad
\llbracket D\oplus E\rrbracket
=\llbracket D\rrbracket\oplus\llbracket E\rrbracket.
\]

Every retained equation has equal interpretations by construction. If \(\llbracket L\rrbracket=\llbracket R\rrbracket\), multiplying on either side by fixed matrices and taking block sums with fixed matrices preserve equality. Induction on a typed context therefore gives

\[
\llbracket C[L]\rrbracket=\llbracket C[R]\rrbracket
\]

for every admissible context. Arbitrary finite port graphs with a typed hole can be expressed by sequential and parallel assembly using a topological ordering and wire permutations, so this covers every admitted surrounding graph. Applying both resulting matrices to any input vector proves soundness under data substitution as well.

The interpretation maps raw diagrams to source matrices. The converse translation is the normal form defined next. Its interpretation is exactly its input matrix; the completeness proof also proves that translating any diagram to its matrix and back gives a derivably equal diagram. These two directions establish the required expressivity, including zero widths.

## 7. Completeness for unbounded diagrams and widths

### 7.1 Iterated operations

Define

\[
\begin{array}{lll}
\mu_0=\eta,&\mu_1=1_1,&\mu_{k+1}=\mu(\mu_k\oplus1_1),\\
\delta_0=\epsilon,&\delta_1=1_1,&\delta_{k+1}=(\delta_k\oplus1_1)\delta
\end{array}
\]

for $k\geq1$ in the recursive clauses. Thus \(\mu_k:k\to1\) adds $k$ inputs and \(\delta_k:1\to k\) copies an input $k$ times.

The equations in §5 give, by induction,

\[
\begin{aligned}
\delta_q\mu_p
&=\mu_p^{\oplus q}\,\pi_{p,q}\,\delta_q^{\oplus p},\qquad\text{(1)}\\
\delta_q[a]&=[a]^{\oplus q}\delta_q,\qquad\text{(2)}\\
[a]\mu_p&=\mu_p[a]^{\oplus p},\qquad\text{(3)}\\
\mu_k\left(\bigoplus_{i=1}^k[a_i]\right)\delta_k
&=\left[\sum_{i=1}^k a_i\right].\qquad\text{(4)}
\end{aligned}
\]

Here \(\pi_{p,q}\) permutes the $pq$ wires from input-major order \((i,j)\) to output-major order \((j,i)\). In (1), first prove the $q=2$ case by induction on $p$: for $p=0,1$, use the empty-interface law and identity; to pass from $p$ to $p+1$, apply the binary interaction law to the last addition, apply the induction hypothesis to its $p$-input branch, then reassociate the two output sums. Induct on $q$ by applying this $q=2$ result at the first copy and then the $q$-copy hypothesis to one branch. The $q=0$ case is the iterated deletion law; the $p=q=0$ case is \(\epsilon\eta=1_0\).

Equations (2) and (3) follow by the defining binary recursion, using their corresponding binary and empty-interface equations. For (4), the $k=0$ case is \(\eta\epsilon=[0]\), the $k=1$ case is immediate, and the step groups the first $k$ routes, applies the induction hypothesis, and then uses the binary table-addition rule. Associativity and coassociativity align the required groups.

These are finite derivations for each chosen arity. They are not additional assumptions or new rules supplied by the input.

### 7.2 A normal form for every matrix

For $A=(a_{ji}):n\to m$, define

\[
N(A)=
\mu_n^{\oplus m}
\;\pi_{n,m}\;
\left(\bigoplus_{i=1}^{n}\bigoplus_{j=1}^{m}[a_{ji}]\right)
\;\delta_m^{\oplus n}.\qquad\text{(5)}
\]

The order of operations is: copy each input to its $m$ output destinations, apply one coefficient on each route, reorder the routes by destination, and add the $n$ contributions at each output. Its entry from input $i$ to output $j$ is exactly $a_{ji}$.

For empty widths, (5) means

\[
N(A:n\to0)=\epsilon^{\oplus n},
\quad
N(A:0\to m)=\eta^{\oplus m},
\quad
N(A:0\to0)=1_0.
\]

A zero-labelled route can be removed using \([0]=\eta\epsilon\): on the input end the resulting deletion is absorbed by the copy counit law; on the output end the resulting zero is absorbed by the addition unit law. An input with no remaining route is deleted, and an output with no remaining route receives zero. This gives an equivalent sparse normal form, with one route for each nonzero entry. Parenthesizations and route orderings are fixed canonically; alternative choices are related by the discovered associative and commutative equations.

### 7.3 Normal forms respect both assemblies

**Composition.** Let $A:n\to m$ and $B:m\to p$. In \(N(B)N(A)\), the addition at intermediate coordinate $j$ feeds a copy to the $p$ outputs. Apply (1) there. Apply (2) and (3) to move coefficients onto the resulting separate routes, and apply table multiplication to adjacent coefficient actions. There is now one route for every triple \((i,j,k)\), weighted

\[
b_{kj}a_{ji}.
\]

For each fixed input/output pair \((i,k)\), group its $m$ routes by the discovered commutative and associative equations and apply (4). The remaining route has weight

\[
\sum_{j=1}^{m}b_{kj}a_{ji}=(BA)_{ki}.
\]

The resulting diagram is \(N(BA)\). If $m=0$, every such sum is empty and the same argument uses the empty-interface cases of (1)–(4).

**Parallel assembly.** The sparse forms for $A$ and $B$ have disjoint wire and vertex sets. Their parallel assembly is the sparse form of \(A\oplus B\). The off-diagonal entries in the dense form are zero, and the zero-route removal above removes exactly those routes. Hence

\[
N(A)\oplus N(B)=N(A\oplus B)
\]

is derivable.

**Structural maps.** For an identity or permutation matrix, remove its zero entries from (5). Each input and output then has one unit-weight route; \([1]=1_1\) and the unit laws leave exactly the structural wiring.

### 7.4 The completeness theorem

Every raw diagram can be expressed using its labelled vertices, permutations, composition, and parallel assembly. Replace its vertices by the expansions in §5.2, and apply §7.3 inductively along that expression. This produces a finite derivation

\[
D=_{\mathcal E_R}N(\llbracket D\rrbracket).
\]

Therefore, for every $n,m\geq0$ and all finite diagrams $D,E:n\to m$,

\[
\boxed{
D=_{\mathcal E_R}E
\quad\Longleftrightarrow\quad
\llbracket D\rrbracket=\llbracket E\rrbracket.
}
\]

The forward implication is §6. For the reverse implication, normalize each diagram to the same matrix normal form and reverse the second derivation. There is no bound on $n,m$, on the number of vertices, or on the depth of a context. The proof is constructive: its recursive identities specify how to expand each required normalization step into equations retained by the finite miner.

This proves completeness of an equational calculus. It does not assert that arbitrary orientations of all mined equations terminate, that a shortest derivation is found, or that the full catalogue is economical to materialize.

## 8. The separating control

### 8.1 All scalar table entries

Both subjects use the following underlying scalar names and multiplication. Their addition differs in the last row.

| $a$ | $b$ | Boolean $a+b=a\lor b$ | XOR $a+b=a\mathbin{\mathrm{xor}}b$ | Both: $ab=a\land b$ |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 1 | 0 |
| 1 | 0 | 1 | 1 | 0 |
| 1 | 1 | 1 | 0 | 1 |

Both inputs have 16 generated marks. The input/output arities and scalar names agree, while the interpretation of addition and the discovered local equations differ.

### 8.2 The local replacement is discovered

The column followed by the row is \(\mu\delta:1\to1\). Its two routes can be displayed as:

```mermaid
flowchart LR
    i["input x"] --> d["δ"]
    d --> a["coefficient 1"]
    d --> b["coefficient 1"]
    a --> m["μ"]
    b --> m
    m --> o["output"]
```

Using the discovered table-addition equation and \([1]=1_1\),

\[
\mu\delta
=\mu([1]\oplus[1])\delta
=[1+1].
\]

Hence the two compiled calculi derive

\[
\begin{array}{ll}
\text{Boolean:}&\mu\delta=[1]=1_1,\\[2pt]
\text{XOR:}&\mu\delta=[0]=\eta\epsilon.
\end{array}
\]

The direct equation itself is also mined: the Boolean pair has two vertices in total; the XOR pair has four. Both lie below the synthesis bound. This is the same distinction described in [R1, Corollaries 6–7], now obtained without a supplied candidate-rule list.

The open input $x=1$ distinguishes the two results: the outputs are respectively $1$ and $0$. Composing both with a zero map hides the distinction. Such a context is not cancellable, and the calculus never uses equality in one masking context to infer equality of the open maps.

For every admitted context $C[-]$, the Boolean calculus licenses \(C[\mu\delta]=C[1_1]\), while the XOR calculus licenses \(C[\mu\delta]=C[\eta\epsilon]\). This follows from the proved context theorem, not from separately testing all contexts.

### 8.3 An unbounded family

Equation (4) gives, for every $k\geq0$,

\[
\mu_k\delta_k=[\underbrace{1+\cdots+1}_{k\text{ terms}}].
\]

For Boolean scalars this is identity when $k>0$ and zero when $k=0$. For XOR it is identity when $k$ is odd and zero when $k$ is even. This family uses arbitrarily many binary vertices and follows by induction from the bounded rules.

## 9. Efficient local certificates in a derived graph notation

The finite rule miner establishes the stronger bounded-pattern result. For practical replay, the accompanying program also uses a weighted directed acyclic multigraph notation whose moves follow from that calculus.

### 9.1 Data and interpretation

A graph has distinct ordered input and output vertex identifiers, other internal vertices, and separately identified directed edges labelled by elements of $R$. Inputs have no incoming edges; outputs have no outgoing edges. Parallel edges are permitted. At an internal vertex or an output $v$,

\[
z_v=\sum_{e:u\to v}a_ez_u.
\]

The value at each input is supplied by the user. A non-input vertex with no incoming edge has value zero. Acyclicity makes the evaluation well defined.

This notation translates to the finite port calculus: expand an internal vertex with $p$ incoming and $q$ outgoing edges as \(\delta_q\mu_p\); expand input fan-out by \(\delta_q\), output fan-in by \(\mu_p\), and each edge label $a$ by \([a]\). Isolated inputs and outputs use deletion and zero. Conversely, translate a finite-calculus mark $g_A:p\to q$ to a weighted graph with $p$ input vertices, $q$ output vertices, and one edge from input $i$ to output $j$, labelled $a_{ji}$, for each nonzero matrix entry. Translate structural wires to unit-labelled edges and perform sequential assembly by the junction-producing gluing described below; parallel assembly is disjoint union. Equivalently, choose a sequential/parallel expression for the port graph and translate it recursively. Different expression choices give provably equal weighted graphs. The two translations preserve semantics and induce inverse maps on the respective quotients by provable equality, by the two normal-form theorems.

The raw syntax is different from §3: gluing an output vertex to an input vertex leaves an internal junction. Therefore the program removes composition-unit junctions by an explicit move. It does not falsely report these junction-bearing graphs as identical under graph isomorphism.

### 9.2 The three replay moves

| Move | What is inspected | Side conditions and resulting graph |
|---|---|---|
| **ELIM** | One internal vertex $v$, every incoming edge $u\to v$ labelled $a$, and every outgoing edge $v\to w$ labelled $b$ | $v$ must not be a boundary vertex; the certificate must list its full incident edge set. Delete $v$ and its incident edges. For each incoming/outgoing pair create $u\to w$ with label $ba$. Retain every other edge. |
| **ADD** | Two distinct edges with the same ordered source and target | Replace their labels $a,b$ by one edge labelled by the table entry $a+b$. Retain every other edge. |
| **ZERO** | One edge and its label | The label must be the distinguished zero. Delete that edge and retain all vertices and other edges. |

Every claimed result is reconstructed by the checker. Fresh edge identifiers must be distinct. Invariants and boundary orders are checked; certificates cannot silently delete a boundary or omit an incident edge.

For ELIM, each outgoing contribution satisfies

\[
bz_v=b\left(\sum_{e:u\to v}a_ez_u\right)
=\sum_{e:u\to v}(ba_e)z_u.
\]

Thus exactly the added edges replace exactly the removed contribution. Empty incoming or outgoing lists are included. A newly added edge shortcuts an existing directed length-two path, so elimination cannot create a directed cycle in a valid acyclic graph. ADD and ZERO use distributivity and zero absorption. Equations (1)–(4) and the empty-interface laws expand these moves into the bounded calculus.

ELIM inspects an entire star, which may have arbitrarily many edges. It is a **derived rule schema with unbounded patch size**. The separate six-vertex theorem is what establishes a finite bounded basis; the replay implementation does not emit the expanded binary derivation for each ELIM step.

### 9.3 Termination and complete normalization

Each forward ELIM strictly decreases the number of internal vertices. Each ADD or ZERO leaves that number unchanged and strictly decreases the number of edges. The lexicographic measure

\[
(\#\text{internal vertices},\#\text{edges})\in\mathbb N^2
\]

therefore decreases at every step, even though an ELIM step can increase the edge count.

A terminal graph has no internal vertices, no zero-labelled edge, and at most one edge from input $i$ to output $j$. Consequently it is uniquely determined, up to boundary-preserving identifier renaming, by the sparse list

\[
(j,i,a_{ji})\quad\text{with }a_{ji}\ne0,
\]

together with the input and output widths. Since every step is sound, that list is the matrix of the starting graph. Any two terminal graphs reached from the same graph agree; the system is terminating and confluent modulo the stated renaming. Two graphs denote the same matrix exactly when their independently replayed normalizations end at the same sparse list.

The checker compares the terminal lists, not externally evaluated matrices of the two original expressions. Whole-graph evaluation appears only in the separate implementation tests. This provides replayable derivations for arbitrary sizes, subject to available computational resources; no fixed width is built into the normalizer.

## 10. A fresh table presentation: arithmetic modulo four

The same policy is applied to a third input $R=\mathbb Z/4\mathbb Z$, given by the following tables.

| $+$ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| **0** | 0 | 1 | 2 | 3 |
| **1** | 1 | 2 | 3 | 0 |
| **2** | 2 | 3 | 0 | 1 |
| **3** | 3 | 0 | 1 | 2 |

| $\cdot$ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| **0** | 0 | 0 | 0 | 0 |
| **1** | 0 | 1 | 2 | 3 |
| **2** | 0 | 2 | 0 | 2 |
| **3** | 0 | 3 | 2 | 1 |

The derived signature has $6+4+2\cdot4^2=42$ marks. The discovered replacements include

\[
\mu\delta=[2],
\qquad
[2][2]=[0]=\eta\epsilon,
\qquad
\mu_4\delta_4=[0].
\]

The first equation is neither Boolean idempotence nor XOR cancellation. The second exercises multiplication with a nonzero element whose square is zero. The third uses an unbounded-arity family derived from the binary rules. Neither the compiler nor the checker branches on the names “Boolean”, “XOR”, or “modulo four”; those names label the test fixtures only.

## 11. Executable deliverables and verification contract

Two dependency-free Python programs accompany this resolution:

- **`q123_synthesis.py`** implements table validation, generator enumeration, exact bounded-rule membership, finite port-graph enumeration, and small-diagram discovery. Its proof-support tests separately verify that the sufficient equations in §5 and every generated mark's expansion are admitted. The discovery interface does not receive those test equations.
- **`q123_replay.py`** implements weighted graphs, graph assembly, the three certificate moves, normalizers, certificate replay, and contextual checks. Its checker validates local changes and compares terminal sparse graphs. Its test-only evaluator supplies an independent semantic check.

The finite catalogue is supplied intensionally through its exact bounded membership predicate. The complete enumerator is available, but the full six-vertex catalogue is not materialized: the proof establishes its completeness without requiring that potentially large file. The executable discovery demonstration exhausts the specified smaller search space; the implementation report distinguishes that bounded search from the mathematical unbounded completeness result.

### 11.1 Reproduce the checks

Extract `Q123-replay.zip` and run these commands from its directory. Python 3.10 or later suffices; only its standard library is used.

```sh
python3 q123_synthesis.py --self-test
python3 q123_replay.py --self-test
python3 q123_replay.py --check q123_certificates.json
python3 q123_synthesis.py --tables q123_z4_indexed.json --demo
python3 q123_replay.py --semiring q123_z4_named.json --demo
```

The two table files encode the same modulo-four presentation. The synthesis program uses element indices for table entries; the replay program uses element names and an informational subject name. Both files are supplied, so no format conversion is needed.

The bounded enumerator can also be replayed independently:

```sh
python3 q123_synthesis.py --tables q123_z4_indexed.json --enumerate 1 1 2
```

It emits 630 JSON records. These are topologically indexed port-graph records, **not** isomorphism classes: different topological numberings can denote the same raw drawing.

### 11.2 Recorded results

| Scalar input | Generated marks | Exhaustive 1-to-1 records with at most two gates | Sufficient-basis witness pairs checked | Doubled route |
|---|---:|---:|---:|---|
| OR/AND | 16 | 88 | 46 | Identity |
| XOR/AND | 16 | 88 | 46 | Zero |
| Arithmetic modulo four | 42 | 630 | 104 | Coefficient action by 2 |

All 196 witness pairs pass the bounded rule predicate; the maximum combined gate count is six. The OR identity replacement is rejected when checked against XOR tables.

The replay self-test verifies 17,083 acyclic graphs in an explicitly exhaustive domain: one input, two internal vertices, one output, and six possible forward edges, each absent or labelled by one scalar. There are 729 graphs for each two-element input and 15,625 for modulo four. The tests also exercise 359 rectangular boundary graphs at widths zero through two, 540 deterministic random graphs and 108 contexts at input/output widths zero through five, and 90 supplied structural isomorphisms.

Across these checks, 35,929 normalization traces and 146,341 steps are replayed, together with 401 transported steps in surrounding graphs. Fifty-one invalid cases are rejected. All 12 supplied demonstration certificates are checked while the test-only semantic evaluator is replaced by a function that raises if called. Bundle validation binds the named examples to their declared source graphs and binds the three equality examples to their expected target graphs.

The JSON reports record the complete counts, the exhaustive domain, and the deterministic random seed. The complete proofs are §§5–7 and §9; passing finite tests is not used as a substitute for them.

## 12. What the construction gains

**Assembly removes specified structural bureaucracy.** If the source expressions are literal binary syntax trees, different parenthesizations of a chain have different trees. Their translations have the same graph incidence. Similarly, interchange in §3.3 needs no equation application. This is a concrete structural gain over redrawing each source operation as a labelled syntax-tree node. It does not assert a proof-length advantage over a source calculus that already treats those structural laws as definitional.

**Local validation is independent of the surrounding width.** A discovered equation is verified on at most six vertices and then licensed in any admitted context. For the doubled route the reader checks one table cell $1+1$, plus the displayed local derivation or the directly discovered equation. The reader does not have to evaluate both complete surrounding expressions.

**The subject determines the replacement.** The same ports, search bounds, and enumeration procedure produce identity for OR, zero for XOR, and the coefficient action $[2]$ for arithmetic modulo four. A rule valid in one subject is not silently transferred to another.

**The output is generative.** It provides types, permitted assembly, fresh diagrams at arbitrary widths, and rules for reasoning after assembly. A standalone illustration of one matrix product would supply none of those closure guarantees.

No theorem here says that all derived drawings are visually simpler, that the full mined rule catalogue is small, or that normalization is shorter than direct matrix arithmetic. The demonstrated advantages are the exact structural quotient and locally replayable reasoning, with complete expressivity.

## 13. What follows from the subject and what follows from policy

| Item | Source |
|---|---|
| Scalar results, zero, unit, and the OR/XOR distinction | Input tables |
| Meaning of a width and meanings of sequential and parallel assembly | Designated matrix subject |
| Meaning of every generated coefficient-labelled mark | Enumerated small matrix over those tables |
| Which bounded equations are retained | Table-based interpretation of the enumerated diagrams |
| Ordered coordinate wires and free crossings | Designer's medium policy |
| Acyclicity; the three-port generator bound; the three-by-three, six-vertex rule bounds | Designer's synthesis policy, justified by §§5–7 |
| Choice of icons, placement, vertex identifiers, and normal-form ordering | Display and implementation policy |
| Proof irrelevance for equality judgments | The explicitly chosen fragment |

The construction does not infer a unique graphical language from bare semantic equality. It gives one fully specified, transferable design policy and proves what that policy produces.

## 14. Completeness boundaries and proof identity

The theorem covers all ground diagrams over the generated finite signature with arbitrary open **data** ports. It covers replacement by arbitrary matrix diagrams at typed context holes. It does not claim completeness for universal identities with unspecified matrix-valued generator variables, nonlinear scalar operations, feedback cycles, infinite-dimensional maps, or arbitrary mathematical subjects.

The chosen subject distinguishes matrices and their equalities, not proofs of an equality. Certificates are retained as checkable finite records, but the designated semantic judgments are proof-irrelevant. We therefore make no claim that two derivations are equal just because they prove the same matrix equality, nor a claim of completeness for equations between derivations.

This boundary cannot be filled from the scalar tables alone. For an explicit demonstration, retain the same interfaces and matrix arrows, and give each matrix $A$ a group of proof automorphisms $H$, with no proof between unequal matrices. For any abelian group $H$, define vertical proof composition, horizontal proof composition, and parallel proof composition by addition in $H$, with identity $0$. The interchange equations hold by commutativity and associativity. Taking $H=\{0\}$ or $H=\mathbb Z/2\mathbb Z$ gives the same matrices and equality truth values but different numbers of proof automorphisms. An input that supplies only the scalar tables cannot determine which proof semantics was intended. A proof-sensitive task must supply that additional observable structure.

There is also no contradiction with the finite-model obstruction cited in the request. That obstruction concerns arbitrary finitary function symbols on a finite algebra and all their term identities, with a finite unconditional wiring basis on the displayed signature. Finite basability in that general setting is undecidable. [R4, R5] Here the input has verified semiring structure, the requested arrows are linear matrix maps, binary multiplication of boundary values is excluded, and the signature is derived under an explicitly different policy. The proof establishes a positive restricted class rather than a universal finite-basis algorithm.

## 15. Comparison with the supplied baselines

The three repository files below were inspected at the exact requested commit `90b430f`.

| Baseline | What it establishes | Additional result here |
|---|---|---|
| Q29, recovery of acyclic wiring primitives [R2] | Given a finite typed presentation and a total equality decider, recognizes a presentation whose equality is plain acyclic graph isomorphism and returns primitive marks and inverse substitutions. | Derives a calculus with nontrivial local equations. The doubled-route equations are explicit steps, not graph identity. |
| Law-enforcement engine [R3] | Selects from a supplied rewrite basis; its certificates can establish normalization for unbounded word length. | Receives no candidate basis or graphical signature, derives both from tables and policy, and proves completeness over unbounded matrix widths. |
| Finite-model obstruction [R4] | For the stated fixed-signature function-wiring problem, a finite complete diagram basis exists exactly when the finite algebra has a finite ordinary equational basis. | Proves a restricted constructive result with a finite derived signature and a uniform local search bound. It does not decide the unrestricted recognition problem. |

In particular, the law-enforcement baseline should not be dismissed as merely bounded testing: its limitation relevant here is the supplied alphabet and candidate basis, together with the word setting.

## 16. Closure of the request

| Requested issue | Resolution |
|---|---|
| Effective class with withheld finished grammar and rules | Finite semiring tables; policy derives \(\Gamma_R\) and \(\mathcal E_R\), §§2–4 |
| Parts, interfaces, and assembly | Ordered port graphs and typed gluing, §3 |
| What each move inspects and how side conditions are checked | Bounded rule predicate and context witnesses, §4; replay move table, §9 |
| Interchangeable drawings | Exact port-preserving graph isomorphism, §3.3 |
| Translations expressing the designated fragment | Interpretation and matrix normal form, §§6–7 |
| Soundness under every admissible substitution and context | Functorial interpretation and context induction, §6 |
| Every valid equality at arbitrary widths and sizes | Constructive normal-form theorem, §7 |
| Proof distinctions, if requested by the fragment | Proof-irrelevant equality explicitly chosen; inability to infer richer proof identity proved in §14 |
| Gain over drawing syntax or evaluating complete expressions externally | Structural laws by incidence and bounded local verification, §12 |
| OR/XOR control with open interfaces | Complete tables, discovered replacements, and separating input, §8 |
| Replayable derivations and fresh presentation | Programs and certificates, §§9–11; modulo-four tables, §10 |
| Boundary of completeness and comparison with baselines | §§14–15 |

**All issues in Q123 are resolved for the explicitly selected transferable class.** The exclusions in §14 specify the theorem's domain; none is an unproved assumption needed for the claimed result.

## References

**[R1]** Simon Wadsley and Nick Woods, *PROPs for Linear Systems* (2015), Lemmas 2–3, Theorem 5, and Corollaries 6–7. [Paper](https://arxiv.org/abs/1505.00048) · [PDF](https://arxiv.org/pdf/1505.00048).

**[R2]** DiagramaticMaximaliism, *Q29 · Recovering graphical primitives from composition and equality*, commit `90b430f`. [Q29.md](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/archive/docs/research/addressed/Q29.md).

**[R3]** DiagramaticMaximaliism, *Choose how an edit enforces a law*, commit `90b430f`. [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/law_enforcement/README.md) · [Input schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/law_enforcement/SCHEMA.md).

**[R4]** DiagramaticMaximaliism, *Can finite model tables generate a finite complete equational wiring calculus?*, commit `90b430f`. [Specified section](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/archive/docs/research/addressed/macro-boxes.md#can-finite-model-tables-generate-a-finite-complete-equational-wiring-calculus).

**[R5]** Ralph McKenzie, *Tarski's finite basis problem is undecidable*, International Journal of Algebra and Computation 6 (1996), 49–104, [DOI](https://doi.org/10.1142/S0218196796000040). A directly inspected primary alternative proof is Ross Willard, *Tarski's finite basis problem via A(T)*, Transactions of the American Mathematical Society 349 (1997), 2755–2774, [author's PDF](https://www.math.uwaterloo.ca/~rdwillar/documents/Publications/tarski.pdf).
