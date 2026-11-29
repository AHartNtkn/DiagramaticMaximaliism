# Q43-request-02 · Uniform boxicity and the finite-list constraint

## Status and scope

The primary question is **not resolved in this document**. No algorithm is proved for deciding, from an arbitrary finite uncoloured forbidden induced list $F$, whether $\operatorname{Forb}_{\mathrm{ind}}(F)$ has bounded boxicity. The reduction with different boundedness answers in §6 uses auxiliary binary predicates. Safe budget extraction on all bounded inputs also remains unresolved.

The baseline is the [supplied repository analysis at commit b5758a8, especially §9](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5758a8/docs/research/responses/pending/Q43-analysis.md). Its periodic-tiling construction has a computable upper bound on both outcomes. Its threshold result therefore does not settle the present question.

The additional results established below are:

1. A fixed number of optional exceptional vertices cannot change whether the class has bounded boxicity.
2. Repetition with cross edges determined by finitely many fixed vertex labels has a boundedness criterion depending only on permitted two-vertex graphs.
3. Finite forbidden bipartite-matrix classes can be translated effectively to finite uncoloured forbidden split-graph classes, preserving boundedness of Ferrers dimension versus boxicity.
4. Two further explicit finite forbidden lists have unbounded boxicity, including a list defining $3$-sun-free split graphs.
5. The edge-deletion-closed, weakly sparse and complement-weakly-sparse inputs have exact boundedness criteria and computable sufficient budgets. Absence of an eligible forest certifies unboundedness on arbitrary inputs. Matrix criteria cover bounded column size or co-size, exclusion of a constant square, exclusion of an identity matrix, and the star-forest exclusions in Theorem 5.3. On classes excluding an induced matching of some size, the full graph decision is equivalent to the finite-matrix decision.
6. For forbidden binary relational structures the incidence-graph boundedness decision is undecidable. The bounded projections in this reduction have no finite ordinary forbidden basis.

These results rule out specified attempted extensions and supply a precise conditional route through Ferrers dimension. They are not a solution of the general decision problem. No claim is made here that the general problem is known to be open in the literature.

All graphs below are finite, simple and undirected. Write $b(G)\ge1$ for positive-convention boxicity, and

$$
D(\mathcal C)=\sup\bigl(\{1\}\cup\{b(G):G\in\mathcal C\}\bigr).
$$

Thus an empty class has budget one. Every coordinate construction below uses nonempty closed intervals and can use rational endpoints.

## 1. Deleting finitely many exceptional vertices

### Lemma 1.1: adding one vertex costs at most one axis

For every graph $G$ and vertex $v$,

$$
b(G-v)\le b(G)\le b(G-v)+1.
\tag{1}
$$

**Proof.** Restricting any representation proves the first inequality. For the second, start with a representation of $G-v$. On every existing axis, assign $v$ an interval spanning all the existing intervals. Add one axis with intervals

$$
I(v)=[0,0],\qquad
I(u)=[0,1]\quad(uv\in E(G)),\qquad
I(u)=[1,1]\quad(uv\notin E(G),\ u\ne v).
$$

Every pair of old vertices intersects on this new axis. The new vertex intersects exactly its neighbours there. Hence the resulting product representation is exact. Empty and one-vertex graphs satisfy (1) under the stated convention. ∎

### Theorem 1.2: exceptional-vertex assignments preserve boundedness

Consider a hereditary test on vertex-coloured graphs with one default colour and exceptional colours whose total number of assigned vertices is at most $a$. Heredity here means that restricting a passing assignment to an induced subgraph still passes.

Let $\mathcal C$ be the uncoloured graphs admitting some passing assignment, and let $\mathcal C_0$ be the graphs passing when every vertex receives the default colour. Then

$$
\boxed{D(\mathcal C_0)\le D(\mathcal C)\le D(\mathcal C_0)+a.}
\tag{2}
$$

In particular,

$$
\boxed{D(\mathcal C)<\infty\iff D(\mathcal C_0)<\infty.}
\tag{3}
$$

**Proof.** An all-default assignment is an allowed assignment, so $\mathcal C_0\subseteq\mathcal C$. Conversely, take a passing assignment for $G\in\mathcal C$, and let $A$ be its exceptional vertices. Heredity gives $G-A\in\mathcal C_0$. Iterating (1) gives

$$
b(G)\le b(G-A)+|A|\le D(\mathcal C_0)+a.
$$

Taking suprema proves (2), including the empty-class convention. ∎

If the coloured test is given by a finite forbidden list, the finite forbidden list for $\mathcal C_0$ is explicit: retain just the forbidden patterns using only the default colour, and erase that colour. Constraints mentioning exceptional colours do not affect the boundedness verdict.

**Application to the supplied construction.** In its all-default case, the remaining degree bound is a fixed constant $\Delta$. Esperet's bound gives $b(G)\le\Delta^2+2$ for graphs of maximum degree at most $\Delta$ [E]. Thus a construction of this form has the upper bound

$$
D(\mathcal C)\le\Delta^2+2+a
$$

on both tiling outcomes. Altering only the tests enabled by finitely many markers cannot turn that construction into the requested boundedness reduction. This conclusion does not apply to encodings in which the number of structurally distinguished vertices is unbounded.

## 2. Repetition controlled by finitely many labels

### Theorem 2.1

Let $\mathcal C$ be a hereditary class of graphs labelled by $[m]$, with $m\ge1$, such that every underlying graph has boxicity at most $H\ge1$. Fix a matrix $R\in\{0,1\}^{m\times m}$.

For any finite ordered sequence $G_1,\ldots,G_r\in\mathcal C$, use disjoint copies of its graphs; repetitions are allowed. Retain every edge within each $G_i$. For vertices $x\in G_i$, $y\in G_j$, with $i<j$, add the cross edge exactly when

$$
R_{\lambda(x),\lambda(y)}=1.
$$

Let $\mathcal A_R(\mathcal C)$ be the resulting graph class. Exactly one of the following alternatives holds.

* Some permitted two-vertex graph is a nonedge with labels $a,b$ and $R_{a,b}=R_{b,a}=1$. Then $\mathcal A_R(\mathcal C)$ has unbounded boxicity.
* No such labelled nonedge is permitted. Then

$$
\boxed{D(\mathcal A_R(\mathcal C))
\le mH+\binom m2(2H+2).}
\tag{4}
$$

For $a=b$, the condition is $R_{a,a}=1$. If $\mathcal C$ is specified by a finite forbidden labelled list, the alternative is decidable by testing its finitely many labelled two-vertex graphs.

### Proof of the unbounded alternative

Use $r$ copies of the permitted nonedge, naming their vertices $a_i,b_i$. Then every $a_i b_i$ is a nonedge and every $a_i b_j$, $i\ne j$, is an edge.

On a single interval axis, at most one diagonal nonedge can have the $a$-interval strictly to the left of the $b$-interval. Two such pairs would imply

$$
r(a_i)<\ell(b_i)\le r(a_j)<\ell(b_j)\le r(a_i),
$$

where the weak inequalities follow from the required cross intersections. This is impossible. At most one diagonal nonedge can have the reverse orientation, by the same argument. Thus one axis separates at most two diagonal nonedges, and

$$
b(G)\ge\lceil r/2\rceil.
$$

### Proof of the bounded alternative

Construct coordinates separately for each label and each unordered pair of distinct labels. On each such coordinate, every vertex with an unrelated label receives an interval spanning the entire coordinate. It therefore suffices to realize the adjacencies for the selected labels while preserving every adjacency between them.

**One label $a$.** If $R_{a,a}=1$, its vertices form a clique: an internal nonedge would contradict the hypothesis, and cross edges are prescribed. No axis is needed. If $R_{a,a}=0$, its induced graph is a disjoint union of restrictions of the factors. It has boxicity at most $H$: translate layouts of the restrictions into disjoint coordinate ranges. This uses at most $mH$ axes over all labels.

**Two labels $a\ne b$.** Give every factor an $H$-axis layout and normalize its endpoints into $[0,1]$. Write $\ell(x),r(x)$ for endpoints on one original axis.

If $R_{a,b}=R_{b,a}=1$, all relevant pairs are edges by the hypothesis, so no axis is needed.

If both entries are zero, use two axes for each original axis:

| Label | First interval | Second interval |
|---|---|---|
| $a$ | $[-1,r(x)]$ | $[\ell(x),2]$ |
| $b$ | $[\ell(x),2]$ | $[-1,r(x)]$ |

For vertices in the same factor, intersecting on both axes is equivalent to intersecting on the original axis. Vertices of the same label intersect automatically. To remove all pairs from different factors, add the following two axes, with $M>r+2$:

$$
a\in G_i:\ [-M,i],\ [i,M];
\qquad
b\in G_j:\ [j,M],\ [-M,j].
$$

Intersection on both requires $i=j$. The total is $2H+2$ axes.

If the two entries differ, suppose the prescribed cross edges are those with the $a$-vertex in a later factor, $i>j$. Set $\varepsilon=1/4$ and $M>r+2$. For each original axis use

$$
\begin{array}{c|cc}
&\text{first interval}&\text{second interval}\\
a\in G_i&[-M,i+\varepsilon r(a)]&[-M,i-\varepsilon\ell(a)]\\
b\in G_j&[j+\varepsilon\ell(b),M]&[j-\varepsilon r(b),M].
\end{array}
$$

For $i>j$, both cross-intersection inequalities hold. For $i<j$, both fail. For $i=j$, they reduce to

$$
r(a)\ge\ell(b),\qquad \ell(a)\le r(b),
$$

which are the original intersection conditions. Same-label intervals all intersect at $-M$ or $M$. Reverse factor indices for the other asymmetric case. This needs $2H$ axes.

Every desired edge survives every coordinate, and every nonedge is separated in the coordinate group for its label or label pair. If no coordinate is needed, the resulting graph is complete; use one constant coordinate, still within (4). Summing the bounds proves (4). ∎

**Consequence.** This repetition operation cannot distinguish a global tiling defect from satisfiable factors through unbounded boxicity. Its verdict is already fixed by permitted two-vertex factors. The conclusion covers ordered repetition as well as symmetric cross-edge rules, but does not cover rules depending on unbounded position data.

## 3. An effective reduction from Ferrers dimension

This section provides a complete translation of one possible source problem. It does **not** prove that the source problem is undecidable or decidable.

### 3.1 Matrices and split graphs

A bipartite matrix $B$ has row set $A$, column set $U$, and entries in $\{0,1\}$. Row and column permutations are allowed when testing a forbidden submatrix. Row and column deletion are the induced-substructure operations.

A matrix is **Ferrers** when its row neighbourhoods are linearly ordered by inclusion. Define $\operatorname{fdim}(B)\ge1$ as the minimum number of Ferrers matrices, on the same row and column sets, whose entrywise intersection is $B$.

Let $S(B)$ be the graph in which $A$ is a clique, $U$ is independent, and $au$ is an edge exactly when $B(a,u)=1$. Let $T(B)$ instead make both $A$ and $U$ cliques. Then

$$
b(T(B))=\operatorname{fdim}(B),
\qquad
\boxed{\tfrac12\operatorname{fdim}(B)
\le b(S(B))\le\operatorname{fdim}(B)+1.}
\tag{5}
$$

**Proof.** In an interval graph where each of two specified parts is a clique, each part has a common interval point. If the common point for $A$ precedes that for $U$, a cross pair intersects exactly when the right endpoint of its $A$-interval is at least the left endpoint of its $U$-interval. The resulting row neighbourhoods are nested. Reversing the point order gives the same conclusion with left and right reversed.

Conversely, order the columns of a Ferrers matrix so that every row's ones form a prefix. If the prefix in row $a$ has length $q_a$, assign $a$ the interval $[0,q_a]$, and column $j$ the interval $[j,|U|+1]$. Both sides are cliques and the cross matrix is exact. Applying this coordinate by coordinate proves the equality in (5).

Given any $d$-axis representation of $S(B)$, normalize each coordinate's endpoints into $[0,1]$, then replace it by the two extensions in the first table in §2. Both sides become cliques, while their cross intersections remain unchanged. This gives $b(T(B))\le2b(S(B))$. Conversely, from a representation of $T(B)$, one additional axis with distinct integer points for $U$ and an interval spanning them for each vertex of $A$ produces $S(B)$. This proves (5). Empty sides satisfy the inequalities under the positive convention. ∎

### 3.2 Eliminating the specified split partition

Let $\mathcal Q$ be an explicit finite list of forbidden bipartite matrices. Let $p\ge2$ bound the total number of rows and columns of every matrix in $\mathcal Q$. A split partition $V(G)=A\mathbin{\dot\cup}U$ is **passing** if $A$ is a clique, $U$ is independent, and its cross matrix avoids $\mathcal Q$.

Let $\mathcal K_{\mathcal Q}$ be the uncoloured graphs admitting a passing partition. There is a computable finite uncoloured forbidden induced list for this class, all of whose graphs have order at most

$$
\boxed{M=\max\{5,\ p(1+p+p^2)\}.}
\tag{6}
$$

**Proof.** First, any two split partitions $(A,U)$ and $(A',U')$ differ on at most two vertices. The set $A\cap U'$ is simultaneously a clique and an independent set, so has size at most one. The same is true of $U\cap A'$.

If $G$ is not split, it has an induced $2K_2$, $C_4$, or $C_5$, by the split-graph characterization [FH]. Such a graph already fails to admit a passing partition.

Now suppose $G$ is split but admits no passing partition. Fix one split partition $P$. Construct a search tree with levels $0,1,2$. A node at depth $j$ records an assignment obtained by changing the side of $j$ distinct vertices relative to $P$. At every node choose a witness $W$ of at most $p$ vertices that this assignment fails. A structural failure of being a split partition is witnessed by two vertices. Otherwise, a forbidden cross matrix supplies the witness. Such a witness exists because no assignment passes.

At depths zero and one, create one child for each vertex of $W$ whose side has not previously changed, and change that vertex's side. Intermediate assignments need not be split partitions; their two-vertex structural witnesses are included in the search. Each node has at most $p$ children. Let $X$ be the union of all chosen witness sets. Every changed vertex belongs to $X$, since it was selected from its parent's witness. Then

$$
|X|\le p(1+p+p^2).
$$

Suppose $G[X]$ admitted a passing partition $P^*$. Both $P|_X$ and $P^*$ are split partitions, so their difference set $Y$ has size at most two. Start at the root and follow children that change vertices in $Y$. At a node reached this way, every already changed vertex agrees with $P^*$. Because the node's witness is a subset of $X$, some vertex of that witness must still disagree with $P^*$; otherwise the witness would also invalidate $P^*$. The corresponding child therefore exists. After at most two changes, no disagreement remains, but the final node still has a failure witness in $X$, a contradiction. Hence $G[X]$ has no passing partition.

The class $\mathcal K_{\mathcal Q}$ is hereditary, by restricting a passing partition. We have proved that every graph outside it has a forbidden induced subgraph of order at most $M$. Enumerate every finite simple uncoloured graph of order at most $M$; for each one, enumerate all partitions and test the displayed conditions. Output precisely the graphs admitting no passing partition. This finite list defines $\mathcal K_{\mathcal Q}$. Isomorphism duplicates may be removed but do not affect correctness. If the empty matrix is forbidden, the same enumeration includes the empty graph and defines the empty class correctly. ∎

### 3.3 The exact conditional implication

Let $\mathcal B_{\mathcal Q}$ be the matrices avoiding $\mathcal Q$. Equations (5) and (6) give

$$
\sup_{B\in\mathcal B_{\mathcal Q}}\operatorname{fdim}(B)<\infty
\iff
D(\mathcal K_{\mathcal Q})<\infty.
\tag{7}
$$

Therefore an undecidability theorem for bounded Ferrers dimension from a finite forbidden-matrix list would imply the requested negative answer, with the actual uncoloured list produced by the enumeration above. A general decision algorithm for the requested graph problem would conversely decide this matrix problem.

The missing result is the boundedness theorem or reduction for arbitrary finite $\mathcal Q$. Matrix entries alone do not resolve the tiling difficulty: forbidding induced submatrices is preserved by arbitrary row and column deletion, whereas a rule referring to consecutive rows or columns is not. An additional argument must handle this difference; (7) does not supply it.

## 4. Further finite forbidden classes with unbounded boxicity

Write $P_n$ and $C_n$ for the path and cycle on $n$ vertices. Define the $3$-sun $S_3$ by a clique $\{a_1,a_2,a_3\}$, an independent set $\{u_1,u_2,u_3\}$, and cross edges $a_i u_j$ exactly when $i\ne j$.

Both of the following finite uncoloured lists define classes of unbounded boxicity:

$$
F_{\mathrm{bip}}=\{K_3,C_5,C_6,C_7,C_8,C_9,P_9\},
\qquad
F_{\mathrm{split}}=\{2K_2,C_4,C_5,S_3\}.
\tag{8}
$$

### 4.1 The explicit witness graphs

For odd $k=2r-1$, let $T_k$ be the tree with root $z$ and $r!+1$ paths of length $k+1$ starting at $z$, with no other identified vertices. Call these paths its arms. Name a non-root vertex $v_{h,j}$, where $h$ is its depth and $j$ its arm index. Define

$$
uv\in E(G_k)
\iff d_{T_k}(u,v)\le k
\text{ and }d_{T_k}(u,v)\text{ is odd}.
\tag{9}
$$

These are the graphs of Chandran–Francis–Mathew [CFM, §4, Figure 1]. Their Theorem 1 and Lemmas 9–10 establish that $G_k$ is chordal bipartite and that

$$
b(G_k)>\frac{k+1}{4},
\qquad
b(G_k^+)>\frac{k+1}{2},
\tag{10}
$$

where $G_k^+$ completes both depth-parity parts to cliques. The next argument verifies the additional induced-path restriction needed for the finite list in (8).

### 4.2 A complete proof that $G_k$ is $P_9$-free

For non-root vertices of opposite depth parity, (9) says they are adjacent precisely when they have the same arm index or their depths sum to at most $k$. The root is adjacent to every odd-depth vertex. It cannot be a vertex of an induced $P_9$: it would have at least four neighbours among the other path vertices.

Suppose distinct non-root vertices $v_1,\ldots,v_9$ induce a path in that order. Choose $a=v_i$, with $i$ odd, of minimum depth among the five odd-indexed vertices. Let $b=v_j$, with $j$ even, be nonconsecutive with $a$. Since $ab$ is a nonedge, their arm indices differ. Every path-neighbour $c$ of $b$ must have the same arm index as $b$. Otherwise its edge to $b$ gives

$$
h(b)+h(c)\le k.
$$

Minimality of $h(a)$ then gives $h(b)+h(a)\le k$, contradicting the nonedge $ab$.

If two consecutive even indices $j,j+2$ are both nonconsecutive with $i$, this conclusion makes $v_{j-1},v_j,v_{j+1},v_{j+2}$ have the same arm index. The opposite-parity vertices $v_{j-1},v_{j+2}$ are then adjacent, a chord. For $i=1$, use $j=4$; for $i=3$, use $j=6$; for $i=7$ or $9$, use $j=2$. Thus $i=5$.

Applying the conclusion at $v_2$ and $v_8$, the triples $v_1,v_2,v_3$ and $v_7,v_8,v_9$ each have a constant arm index. The edges $v_3v_4$ and $v_6v_7$ must join different arm indices: equality would respectively force the chords $v_1v_4$ and $v_6v_9$. Consequently,

$$
h(v_3)+h(v_4)\le k,
\qquad h(v_6)+h(v_7)\le k.
$$

The nonedges $v_3v_6$ and $v_4v_7$ imply

$$
h(v_3)+h(v_6)>k,
\qquad h(v_4)+h(v_7)>k.
$$

Adding the first two and the last two inequalities gives a contradiction. Hence $G_k$ is $P_9$-free.

### 4.3 The bipartite list

The class defined by $F_{\mathrm{bip}}$ is exactly the $P_9$-free chordal bipartite graphs. Indeed, a shortest odd cycle is induced; lengths $3,5,7,9$ are explicitly forbidden, and every induced cycle of length at least ten has an induced $P_9$. Hence a permitted graph is bipartite. Its induced even cycles longer than four are excluded by $C_6,C_8$ or by $P_9$. The converse follows from the definitions.

Every $G_k$ is therefore permitted. Given $d\ge1$, the explicit choice $k=4d-1$ gives

$$
b(G_{4d-1})>d,
\qquad
|V(G_{4d-1})|=1+4d\bigl((2d)!+1\bigr).
$$

This proves unboundedness for the first list. The separate $C_9$ exclusion matters: $C_9$ has no induced $P_9$.

### 4.4 The split list

Let $A$ be the odd-depth part of $G_k$, and let $U$ be its even-depth part. Let $H_k$ result from making $A$ a clique and retaining $U$ as independent.

It is split, so it avoids $2K_2,C_4,C_5$ [FH]. It also avoids $S_3$. To see this, observe that the displayed clique/independent partition of $S_3$ is unique: every clique has at most three vertices, and its only independent set of size three is $\{u_1,u_2,u_3\}$. Thus an induced $S_3$ in $H_k$ would use three vertices of each specified part. Removing the three clique edges would give an induced $C_6$ in $G_k$, contrary to chordal bipartiteness.

For any graph $H$ with two specified parts, completing both parts to cliques costs at most a factor of two in boxicity. The two interval extensions in §3.1 prove this without assuming that $H$ is bipartite. Applying them to $H_k$ gives

$$
2b(H_k)\ge b(G_k^+)>\frac{k+1}{2},
\qquad
b(H_k)>\frac{k+1}{4}.
$$

Thus $H_{4d-1}$ is an explicit member of $\operatorname{Forb}_{\mathrm{ind}}(F_{\mathrm{split}})$ with boxicity greater than $d$. This proves the second assertion in (8). Completing the other part instead gives the same bound separately.

The split example excludes every thick split crown of order at least six, since selecting any three matched index pairs in such a crown gives $S_3$. Excluding the first such crown therefore does not repair the insufficient criterion stated in the request.

## 5. A decidable case with arbitrary ordinary forbidden subgraphs

There is a boundedness decision and safe-budget algorithm when the input class is closed under edge deletion as well as induced subgraphs. This condition on the **induced** input list is itself decidable. For each $H\in F$, check that no permitted graph on $V(H)$ contains all the edges of $H$. If a permitted supergraph exists, deleting edges gives the forbidden $H$. Conversely, any edge deletion that leaves the class has such a witness on the vertices of a newly induced forbidden graph. When the check passes, avoidance of $F$ as ordinary subgraphs and as induced subgraphs define the same class.

Write $I(J)$ for the graph obtained by subdividing every edge of $J$ once. It has one old vertex for each vertex of $J$ and one new vertex for each edge. Call a forest $T$ eligible if it embeds as an ordinary subgraph in $I(P)$ for some forest $P$. Equivalently, in each component one can choose a bipartition with all vertices of degree greater than two on the old side. To see sufficiency, treat each degree-two vertex on the new side as an edge between its two old neighbours. For a degree-one new vertex add a fresh old endpoint, and for an isolated new vertex add two. The host is a forest since a cycle would project to a cycle in the given component. This construction in fact gives an **induced** embedding. It includes isolated old vertices. Distinct components can use disjoint hosts.

**Theorem 5.1.** If the input passes the edge-deletion check, its class has bounded boxicity exactly when $F$ contains an eligible forest. The positive case has an effective uniform budget. For *every* finite induced input, including those failing the check, absence of an eligible forest certifies unboundedness.

### High-girth graphs whose subdivisions need many axes

For any integers $d,g\ge1$ there exists a finite $J$ of girth greater than $g$ such that $b(I(J))>d$. We need the dimension assertion for the subdivision itself. A large vertex chromatic number of $J$ alone does not give it. [Trotter and Wang, *Incidence Posets and Cover Graphs*](https://arxiv.org/abs/1308.2471)

In a $d$-axis layout, order the old vertices by increasing right endpoint and by decreasing left endpoint on each axis, resolving ties arbitrarily. For each edge $uv$ of $J$ and each third old vertex $w$, some one of these $2d$ orders puts $w$ before both $u$ and $v$. Indeed, separate $w$ from the edge vertex of $uv$ on an axis. Both endpoint boxes meet the edge box, so strict separation gives the required order.

For any $2d$ orders on $n$ vertices, form a graph $A$ of allowed pairs: a pair is allowed exactly if every third point precedes both endpoints in at least one order. There is a computable $r=r(d)\ge3$ such that $A$ contains no $K_r$. On $r$ points one can successively take monotone subsequences of the first order in each of the others, ultimately leaving three points. Their middle point is never first. For example start with target size 3 and apply $k\mapsto(k-1)^2+1$ a total of $2d-1$ times, by the elementary Erdős–Szekeres subsequence bound. Double-counting $r$-sets, each of which contains a missing pair, shows that at least $n(n-1)/(r(r-1))$ pairs are disallowed.

Here is a strengthened form useful below. Fix $m\ge2r$. Use $m$ equally large parts on $n$ vertices ($m\mid n$). Select cross pairs independently with probability $p=n^{-1+1/(2g')}$, with $g'=\max(g,3)$. For each choice of one vertex from each of any $r$ distinct parts, at least one cross pair is disallowed by the orders. By averaging over a uniformly random such transversal, at least a $1/\binom r2$ fraction of all cross pairs are disallowed. This argument still applies to subsets retaining at least half of each part: restrict to equal half-parts first. In particular on any such subset there are at least $c n^2$ disallowed cross pairs, for a constant $c>0$ depending only on $m,r$ (rounding down within parts is harmless for large $n$). The probability that all selected edges on some such subset are allowed by some orders is at most
$$
2^n(n!)^{2d}\exp(-cpn^2)=o(1).
$$
The orders on a subset can be extended to the whole set. The expected number of cycles of lengths at most $g'$ is at most $\sum_{i=3}^{g'}(np)^i=O_{g'}(\sqrt n)$. With probability tending to one it is less than $n/(2m)$. Delete one vertex from each short cycle. Every part retains at least half its vertices, so the remaining graph has the claimed incidence obstruction. This proves the lemma with an additional proper $m$-colouring. It works for arbitrarily large fixed $g$ *after* $m$ has been fixed in terms of $d$.

If $F$ has no eligible forest, take $g$ larger than the maximum forbidden order. Every forbidden-size induced sample of $I(J)$ is a forest with all degree-greater-than-two vertices old. Hence $I(J)$ is permitted. The argument works for each $d$. Exhaustive search for the finite witness terminates by the lemma.

### A safe budget on the edge-deletion-closed inputs

Suppose $T\in F$ is eligible and choose the forest $P$ constructed above. Treat the empty forbidden graph separately, with budget one. Put $a=\max(1,|V(T)|)$ and $p_0=\max(1,|V(P)|)$. Every permitted $G$ excludes $T$ as an ordinary subgraph. A graph of minimum degree at least the order of a forest contains it by greedy embedding, including fresh roots for its components. Thus $G$ is $a$-degenerate. Orient its edges acyclically with indegree at most $a$ by reversing a degeneracy deletion order and orienting from earlier to later vertices in the resulting order.

Form $K$ on $V(G)$ by retaining edges and joining every pair with a common outneighbour. For every set $X$, old edges contribute at most $a|X|$ edges of $K[X]$. New pairs witnessed in $X$ contribute at most $c_0 |X|$, where $c_0=\binom a2$. Assign each remaining pair to one outside witness. Each witness receives at most $c_0$ different pairs. Divide its assigned pairs among $c_0$ batches with no repeated witness in a batch. Within each batch the graph $J'$ of pairs on $X$ has $I(J')$ as an ordinary subgraph of $G$, using the distinct witnesses outside $X$. It cannot contain $P$ as an ordinary subgraph, since this would embed $T$ in $G$. Hence $J'$ is $p_0$-degenerate. We obtain
$$
 |E(K[X])|\le (a+c_0+c_0p_0)|X|.
$$
When $c_0=0$ there are no new pairs. Greedy deletion and reverse colouring give a proper colouring of $K$ with $q=2(a+c_0+c_0p_0)+1$ colours. Any two colours induce a forest in $G$: the latest vertex of a bichromatic cycle has two same-colour inneighbours joined in $K$.

For completeness each such forest has a two-axis layout. Root its trees, order the vertices by depth-first preorder (distinct trees successively), and use as first interval the range of preorder ranks in the vertex's subtree. Intersections are exactly ancestor comparisons within a tree. Use $[h,h+1]$ at depth $h$ on the second axis. Among comparable distinct vertices this keeps exactly parent–child edges. For each colour pair, use the resulting forest layout on its two parts, doubling its axes by the two one-sided extensions of §2 to make each part a clique on those axes. Give unrelated colours enclosing intervals. One further axis per colour separates that colour internally by distinct points and gives all other vertices enclosing intervals. This constructs the sufficient budget $q+4\binom q2$ with integer endpoints. It completes the classification under the edge-deletion hypothesis.

### Removing the edge-deletion assumption for weakly sparse classes

Call a class weakly sparse if its members omit some $K_{t,t}$ as an ordinary subgraph. For a finite induced specification this condition is decidable. It is equivalent to bounding both induced cliques and induced bicliques. In one direction, an unbounded clique or biclique contains every fixed biclique as a subgraph. In the other, apply ordinary Ramsey separately to both parts of a sufficiently large biclique subgraph. Whether all cliques, or all balanced bicliques, are permitted can be tested directly on the list by induced embeddability in those two families.

**Theorem 5.2.** On all weakly sparse inputs the exact criterion is again the presence of an eligible forest in $F$, with a computable safe budget on success. If instead the *complement* class is weakly sparse, the exact criterion is exclusion of some complement of a matching $\overline{nK_2}$, also with a computable safe budget.

For the first assertion only sufficiency still needs proof. If $T$ is an eligible forbidden forest and $P$ is as above, then $G$ excludes $I(P)$ **inducedly**. The theorem of Atminas and Lozin on forbidding an induced clique, biclique and forest supplies a common degeneracy bound $a\ge1$. Its bound can be extracted without evaluating Ramsey numbers from the paper: their spanning-tree assertion (Theorem 2) gives a large finite branching tree such that every supergraph on its vertices contains an excluded induced clique, biclique or a tree containing $T$ inducedly. Enumerate the branching and height parameters and check all supergraphs on that finite vertex set until this condition holds. Such an ordinary tree subgraph is then impossible, and its order is a degeneracy bound by greedy embedding. One may embed a disconnected $T$ inducedly in a tree by attaching a new common root, using a fresh intermediate vertex to each component. [Atminas and Lozin, *A dichotomy for graphs of bounded degeneracy*, §§2–2.3](https://arxiv.org/pdf/2206.09252).

Use the orientation and enlarged graph $K$ from the preceding proof. First colour $G$ properly with $a+1$ colours. For any subset $X$ of one colour, each common outneighbour witnessing a pair on $X$ lies outside $X$. For each edge of $K[X]$ choose one witness. Partition the pairs into at most $c=\binom a2(a+1)$ batches by witness colour and position in the list of pairs assigned to that witness. Within one batch distinct edges have distinct witnesses, and its witness set $Y$ is independent. At most $a|X|$ of these witnesses have an arc **into** $X$, since indegree on $X$ is bounded. Discard their edges. Each remaining witness is adjacent to its two assigned endpoints and has at most $a$ neighbours in $X$, all incoming. Sample a subset $X'$ of $X$ by independent fair coins. In a batch of original size $e$, the expected number of surviving witnesses whose trace is exactly their assigned pair is at least $2^{-a}(e-a|X|)$. The corresponding simple graph on $X'$ cannot contain $P$ even as an ordinary subgraph: independent row and witness sets and the exact two-element traces would realize $I(P)$ inducedly by keeping only the selected witnesses and rows. Its edge count is at most $p_0|X|$. Therefore $e\le (a+2^a p_0)|X|$.

It follows that on each original colour the augmented graph has degeneracy at most $2c(a+2^a p_0)$. Refine each original colour with a disjoint palette of $2c(a+2^a p_0)+1$ colours. This gives a proper colouring of $K$ including when $a=1$; the forest layout proof now applies with $q=(a+1)(2c(a+2^a p_0)+1)$. The high-girth subdivision obstruction gives necessity without any sparsity assumption.

For the complement assertion, let $H=\overline G$. If the complement class admits arbitrary induced matchings, the Roberts graphs give unboundedness. Otherwise fix $n$ with no induced $nK_2$ in any $H$. It can be computed from the input as in the Roberts test. The complement class is weakly sparse and excludes the forest $nK_2$, so the same degeneracy theorem gives a bound $a$ for $H$. Given a matching of size $m$ in $H$, join two matching edges in a new graph when there is a cross edge between their endpoints. Every $s$-vertex subgraph of this conflict graph has at most $2as$ edges by restricting $H$ to the $2s$ endpoints. A greedy colouring with $4a+1$ colours yields an induced matching of size at least $m/(4a+1)$. Hence a maximal matching of $H$ has at most $(4a+1)(n-1)$ edges, whose endpoints cover every edge. The other vertices form a clique in $G$. Restoring the cover by Lemma 1.1 gives budget $1+2(4a+1)(n-1)$. This proves the second assertion.

### The matrix decision when each column is small or co-small

Here is an application of the subdivision lemma to §3. Suppose the input guarantees that each column contains at most $r$ ones or at most $r$ zeros, for a supplied $r\ge1$. One instance of this promise is directly recognizable: if a forbidden matrix consists of one column with $a$ ones and $b$ zeros, take $r=\max(1,a,b)$. A column with at least $a$ ones and $b$ zeros would realize the pattern. The same argument works if a pattern on zero columns bounds the row count. Split any permitted matrix into its light columns (at most $r$ ones) and the remaining heavy columns. Each submatrix remains permitted. If the two subfamilies have safe Ferrers budgets $h_1,h_2$, the full matrix has budget $h_1+h_2$: extend each factor by ones on the omitted columns, keeping the rows nested, then intersect. Thus one can decide the two pure cases separately, adding the one-column exclusion of $r+1$ ones or zeros to the input as appropriate.

For light columns let $L$ be the augmented list. Test whether some member embeds as a submatrix of the vertex-by-edge incidence matrix of a forest. This is finite: nonzero column sums must be at most two, columns of sum two must specify distinct edges, and these edges must be acyclic. Give each singleton column a new private endpoint and each empty column two new ones. Include all rows as vertices, including isolated rows. This constructs the required forest $P$. If no member passes, incidence matrices of the large-girth witnesses above avoid $L$: on any forbidden-size sample the selected endpoints and edge vertices form a piece of a subdivided forest, respecting the two sides. The Ferrers dimensions of these matrices are unbounded. Indeed, from $h$ Ferrers factors one obtains the two-clique graph in §3.1 on $h$ axes, and two extra axes make the two sides independent separately, giving $b(I(J))\le h+2$.

If a member passes, form the graph on the rows of a permitted light matrix in which two rows are adjacent when they share a one in some column. For any row subset $X$, fix one witnessing column per edge of this graph on $X$. Take a random subset of $X$ retaining rows independently with probability $1/2$. Each edge survives with its witness restricted to **exactly** the two endpoints with probability at least $2^{-r}$. Thus some restriction has at least $2^{-r}|E(X)|$ edges witnessed by columns of size two. They form a simple graph on at most $|X|$ rows. It excludes the forest $P$ as an ordinary subgraph: keep just its vertices and one witnessing column per edge, obtaining its exact incidence matrix and hence the forbidden submatrix. Writing $p=\max(1,|V(P)|)$, this graph has at most $p|X|$ edges by greedy forest embedding. Consequently $|E(X)|\le 2^r p|X|$ for all $X$. Greedy colouring gives at most $c=2^{r+1}p+1$ row colours, all distinct within each column support. In two orders per colour, put it first with opposite internal orders. For any row outside any support, one of these orders places it before the entire support. On each order use the suffix from the first support member to the end as the column's ones (empty for empty support). The columns are nested on this axis and their intersection over the $2c$ axes gives the original matrix. This is a computable safe budget, including repeated columns.

For the co-small case, let $Z_j$ be the set of at most $r$ zeros of column $j$. Check whether some forbidden matrix embeds in the complement of an identity matrix of some size $t$. To test a pattern of $u$ rows and $v$ columns it suffices to try $t\le u+v$: discard indices unused by both sides. Include the augmented co-small exclusion in this check. If no such pattern embeds, all complements of identity matrices are permitted and need at least $t$ Ferrers factors at size $t$. One Ferrers supermatrix can omit at most one diagonal entry, by nestedness. Otherwise fix a successful $t\ge1$, so the complement of the $t$-identity cannot occur. A minimal subcollection of the $Z_j$ covering their union has fewer than $t$ members. Each member has a private row, and $t$ such private rows and columns would realize exactly the excluded pattern. Hence at most $r(t-1)$ rows contain any zero. One Ferrers factor per such row, keeping its row and filling all others with ones, suffices, with budget one when there are none. This proves boundedness decidable with budget extraction under the stated column promise, for arbitrary additional forbidden submatrices. Transposition gives the same conclusion under the row promise.

### Matrix inputs excluding a constant square

For an unordered binary matrix class given by a finite list $L$, one can decide whether it forbids an all-one square of some order. This happens exactly when some matrix in $L$ is all ones, including the vacuous cases with an empty part. The same test with zeros recognizes exclusion of an all-zero square. These conditions allow unbounded column sizes and co-sizes.

Suppose an all-one square is excluded. The exact test for bounded Ferrers dimension is that **both** $L$ and its transpose contain a pattern embeddable in the vertex-by-edge incidence matrix of a forest. The finite embedding test was given above. If either test fails, the high-girth witnesses, in the corresponding orientation, prove unboundedness. For sufficiency, choose incidence forest hosts $P_1,P_2$ for the two tests. Embed both into a single connected tree $P$ as subgraphs, adding isolated vertices and joining components with fresh paths as necessary. Choose $P$ with at least one edge. In the bipartite graph of a permitted matrix, an induced copy of $I(P)$ must respect the two parts up to a **single** exchange because it is connected. In either orientation it would exhibit one of the forbidden submatrices. The bipartite graph excludes an ordinary biclique by the constant-square hypothesis. Thus all such graphs lie in the finitely specified weakly sparse class forbidding $K_3$, the corresponding induced biclique and $I(P)$. Indeed, in a bipartite graph any ordinary balanced biclique of positive size is induced on its two sides. Theorem 5.2 gives a computable boxicity bound on this larger class, and doubling the axes as in (5) gives a Ferrers budget. This proof also explains why a one-sided test on the input list would be insufficient.

If an all-zero square is excluded, boundedness is equivalent to excluding some complement of an identity matrix. Necessity is the diagonal lower bound above. For sufficiency complement the entries, interpreting the resulting ones as edges of a bipartite graph. This graph omits a biclique as a subgraph and omits an induced matching of size $t$. Each edge of such a matching would have one endpoint on each specified side, and the selected rows and columns would give the forbidden identity of size $t$. The degeneracy and matching argument of Theorem 5.2 yields a computable vertex cover of bounded size for these zero entries. One factor per cover vertex, retaining its original row or column and filling everything else with ones, realizes the original matrix by intersection. If there are no cover vertices one factor suffices.

### Dense inputs and the reverse reduction on classes excluding an induced matching

Write $U_t$ for the identity matrix of order $t$ and $V_t$ for its entrywise complement. For **every** finite matrix input that excludes some $U_n$, boundedness is equivalent to exclusion of some $V_m$, with an effective budget. The two family membership tests use samples of order at most the number of rows plus columns of a forbidden pattern. If every $V_m$ is permitted the diagonal lower bound applies. Otherwise use Atminas's theorem that the rows and columns can each be partitioned into at most $f(n,m)$ parts so that every resulting cell has nested row neighbourhoods. The proof gives a computable $f$: use one if either argument is at most two, and otherwise put $h=2(n-1)(m-1)$ and use $h\max(f(n-1,m),f(n,m-1))^h$. For each cell keep it and turn all entries outside it into ones. The resulting full matrix is Ferrers: cell rows remain nested after adjoining the same columns, and all other rows are full. The intersection of the at most $f(n,m)^2$ factors is precisely the input. [A. Atminas, *Classes of graphs without star forests and related graphs*, Theorem 2.1 and its proof](https://arxiv.org/pdf/1711.01483).

Now suppose an ordinary finite graph specification $F$ excludes some induced matching $nK_2$. On this entire slice, a decision oracle for the finite matrix problem of §3 suffices for the graph decision, in at most **three** calls. If all Roberts graphs are permitted, return unbounded. Otherwise take $n,m\ge2$ such that $nK_2$ and $\overline{mK_2}$ are excluded. These tests are effective since an induced sample of either family on $k$ vertices uses at most $k$ pair indices. By Atminas's Lemma 3.2 every permitted $G$ admits a partition into at most $z=3\cdot 6^{n+m-4}$ parts each of which is a clique or an independent set. [Atminas, Lemma 3.2](https://arxiv.org/pdf/1711.01483).

For each of the three unordered choices of two part types, form a finite forbidden matrix list. For each $H\in F$ enumerate all partitions of its vertices into an ordered pair of parts of the specified types, allowing empty parts, and output each resulting cross matrix. For any matrix $B$, completing the two parts to the prescribed types yields a permitted graph if and only if $B$ avoids this list. This follows in both directions by restricting a forbidden embedding to each distinguished part.

If any of the three matrix verdicts is unbounded, the corresponding completed graphs have unbounded boxicity by the two one-sided extensions on every axis, which give $\operatorname{fdim}(B)\le 2b(G)$ for all three choices. If all three are bounded by $h$, choose a homogeneous partition of $G$ as above. For each pair of parts use its $h$ Ferrers axes, making both parts cliques on those axes by (5) and enclosing every unrelated vertex. Supply a further axis per independent part with distinct points on that part and enclosing intervals elsewhere. This realizes $G$ in at most $z+h\binom z2$ axes. With just yes/no matrix oracles this is a proof of finiteness; with matrix budget extraction it is a computable upper bound. A homogeneous partition and the finite layouts can be found by exhaustive search.

Conversely the translation in §3 always outputs a subclass of the split graphs, which already excludes $2K_2$. Thus the graph decision restricted to classes excluding an induced matching of some size and the unrestricted finite matrix decision compute each other. The same equivalence holds for obtaining safe bounds together with verdicts, using (5) for the reverse numerical transfer. In the three calls above the independent/independent matrix input excludes $U_n$ automatically and hence has the preceding exact decision. Only the split and two-clique calls can require a general matrix oracle.

### Matrices close to Ferrers matrices and a dense obstruction from interval orders

Let $\mathcal I$ consist of the rectangular submatrices of the reflexive order matrices $M_P(x,y)=[x\le_P y]$ of finite interval orders. In such an order, $x<_P y$ means that the right endpoint of interval $x$ strictly precedes the left endpoint of interval $y$. Membership in $\mathcal I$ has a finite test. Enumerate matchings of one entries and check whether changing the entries of one such matching to zero gives a Ferrers matrix. Indeed the strict order matrix is Ferrers, and reflexivity adds the matching of shared row and column identities. Conversely write any Ferrers matrix as $D(i,j)=[s_i<t_j]$, choosing all ranks distinct. For each added one at $(i,j)$ use the interval $[t_j,s_i]$ as both row $i$ and column $j$ in an interval order. Complete each unmatched endpoint with a private endpoint to give an interval for that row or column alone. The matching condition ensures each endpoint is used exactly once. The selected rectangle of the reflexive order matrix is the desired matrix. In particular a member with $u$ rows and $v$ columns has a host on at most $u+v$ elements.

The Ferrers dimension of $M_P$ is the ordinary order dimension of $P$ under the positive convention. Every linear extension contributes a Ferrers factor. In the other direction, given a Ferrers supermatrix $D$ of $M_P$, shrink its row at $x$ to the intersection of its rows at all $z\le_P x$. This still contains the order row at $x$, by transitivity. These new rows are nested since each is one of the original nested rows. Order the elements by decreasing new row under inclusion, breaking ties by a linear extension of $P$. This extends $P$. Any original zero $(x,y)$ has a new zero there and a new one at $(y,y)$, so $y$ strictly precedes $x$. Performing this construction on the factors recovers a realizer.

**Theorem 5.3.** Suppose the permitted matrices can each be partitioned into a bounded number of rectangular cells by partitioning each side, with every cell differing from a Ferrers matrix in at most $e$ positions per row and per column, for a common $e$. Their dimension is bounded exactly when (i) some $V_t$ is excluded and (ii) the forbidden list $L$ contains a member of $\mathcal I$. Both negative tests are valid on *arbitrary* finite lists. With effective partition-size and difference bounds, a positive answer gives a computable budget.

For necessity use the complement identities for (i). If (ii) fails, all canonical interval orders' reflexive matrices are permitted: their rectangular samples belong to $\mathcal I$. Their order dimensions grow without bound. For sufficiency fix a forbidden $Q\in\mathcal I$ and an interval order $P_0$ whose reflexive matrix contains $Q$ as a rectangle. Let $v=\max(2,|P_0|)$. Every permitted full order matrix of an interval order has dimension at most $30v+2$. Indeed the corresponding order omits $P_0$. Kierstead and Trotter’s Corollary 7.2 implies that an interval order of dimension above $30v$ contains every interval order on at most $v$ elements. We use the displayed, slightly larger budget throughout. [Kierstead and Trotter, *Interval orders and dimension*, Theorem 4.1 and Corollary 7.2](https://trotter.math.gatech.edu/papers/111.pdf).

For each permitted cell close to a Ferrers matrix $D$, the bipartite graph of changed entries has maximum degree at most $e$. On each side colour vertices so that any two sharing a changed neighbour have distinct colours. At most $e^2+1$ colours per side suffice by a greedy colouring. In any colour rectangle the changes form a matching. Split its rows into those with an added entry and all others. Every resulting rectangle thus has only added entries, or only missing entries. All these rectangles are still permitted.

* For additions, keep the submatrix on the matched rows and matched columns. It is the **full** reflexive order matrix of the intervals $[t_j,s_i]$ from the construction above. Its dimension is at most $30v+2$. Split both sides into matched and unmatched vertices. In the other three rectangles every entry agrees with $D$, so each contributes just one Ferrers factor. Padding all factors with ones outside their rectangles gives a budget of $30v+5$.
* For missing entries, use the intervals $[s_i,t_j]$ of the missing matches. Any $t$ intervals containing a common point would give $V_t$ on their matched endpoints, since every off-diagonal cross pair then belongs to $D$ and all ranks are distinct. Colour the intervals with at most $t-1$ colours so same-colour intervals are disjoint, greedily reusing a colour after its last right endpoint. For each colour restrict to its matched rows and columns. In increasing interval order this submatrix is strictly upper triangular with all entries above the diagonal one, hence Ferrers. Pad it with ones elsewhere. Intersect these factors with $D$. The intersection enforces every missing diagonal and introduces no error elsewhere, for a budget of at most $t$. If $t=1$ no zeros can occur.

Pad and intersect across the rectangles and then across the original cells. If there were at most $B$ original cells, an explicit total budget is $2B(e^2+1)^2\max(t,30v+5)$. This proves Theorem 5.3.

There is a directly recognizable domain of application. Test whether the class excludes some union of $n$ disjoint $k$-leaf stars with every centre on the row side, and likewise with every centre on the column side. These tests are finite: a forbidden pattern on at most $s$ vertices that occurs in any such union already occurs using at most $s$ stars of at most $s$ selected leaves each, allowing centres or leaves outside the selection. Use $s\ge1$. If both tests succeed, Theorem 5.3's two conditions are an exact boundedness decision. Indeed condition (i) already excludes sufficiently many disjoint stars in both orientations in the entrywise complement, by retaining one leaf per star. Increase $n,k$ to common bounds for the four exclusions. Atminas's Theorem 4.1 then partitions the sides into effectively boundedly many parts so that each cell excludes two disjoint $(2k-1)$-leaf stars with centres on either specified side. Within each side order by increasing number of ones. For two rows in this order, the earlier neighbourhood has at most $2k-2$ elements outside the later one: otherwise the reverse difference has at least as many, giving the two forbidden stars. The same holds for columns. In the terminology of Reed, Scott and Seymour this is a $(2k-2)$-restricted matrix. Their theorem gives a Ferrers matrix at local difference at most $644(2k-2)^4$. This supplies both effective bounds required by Theorem 5.3. [Atminas, Theorem 4.1 and §4.5](https://arxiv.org/pdf/1711.01483) · [Reed, Scott and Seymour, *Near-domination in graphs*, Theorem 3.4](https://people.maths.ox.ac.uk/scott/Papers/neardomination.pdf).

## 6. A reduction for binary relational input and the obstruction to forgetting the relations

Consider the following intermediate problem. The input is an explicit finite list of forbidden induced **relational** structures with binary predicates. One designated predicate $E$ is a directed graph. The quantity being bounded is the boxicity of the once-subdivision of its underlying undirected graph. For this problem the yes/no boundedness decision is undecidable. The result concerns the form of a possible reduction to Q43. Its output signature differs from the required ordinary graph signature.

Use emptiness of a conjunctive grammar over the single terminal $a$. A rule $A\to w_1\mathbin{\&}\cdots\mathbin{\&}w_s$ requires the same word to be derivable by each alternative string of grammar symbols $w_i$. The language has the least derivation semantics. Unary emptiness for these finite grammars is undecidable. We can prepend one terminal to the start language with a fresh start rule, so every accepted word has positive length. [Artur Jeż and Alexander Okhotin, *Conjunctive grammars over a unary alphabet: undecidability and unbounded growth*](https://pureportal.spbu.ru/en/publications/conjunctive-grammars-over-a-unary-alphabet%28ba65e7e4-817e-4df2-bb07-9225bb537c5d%29.html)

Add one binary predicate $R_A$ per nonterminal. For each rule require the following universal implication. For each $w_i$, take a chain of variables from $x$ to $y$ with one link per symbol. Use $E$ for a terminal link, $R_B$ for a nonterminal $B$, and $x=y$ for the empty string. Conjoin all chains, using separate internal variables, and conclude $R_A(x,y)$. Universally forbid the start predicate. Enumerating all structures on at most the maximum number of variables in a clause and retaining violations produces the actual finite relational list, including variable identifications.

If $a^k$ is accepted, no directed walk of length $k$ can occur. Induction on a derivation shows that a walk spelling a derived word forces its endpoints into the corresponding predicate: apply each conjunct's factorization to that **same walk**. Thus there are no directed cycles and the longest walk ending at a vertex has length less than $k$. Colour by this length, obtaining a proper $k$-colouring of the underlying graph $J$. Its incidence graph has a budget depending only on $k$. On the old vertices use two orders per colour, putting that colour first in opposite internal orders. For a vertex $w$ not incident with $uv$, one order puts $w$ before both endpoints, since at most one endpoint has its colour. For each order give the old vertices singleton rank intervals and the edge vertices the interval spanned by their two ranks. Every intended incidence survives, and each unwanted incidence is separated. Add one axis of distinct points for the edge vertices with old intervals enclosing them all. This gives at most $2k+1$ axes.

If the language is empty, fix $d$, choose $m$ as in §5 and take the $m$-partite witness there with girth greater than $2m$. Orient from lower part index to higher. A directed path has length at most $m-1$ and there is at most one directed path between given endpoints: two different paths would give an undirected cycle of length at most $2(m-1)$. Include the trivial path for equal endpoints. Interpret $R_A(x,y)$ exactly when such a path exists and $A$ derives the word of its length. This satisfies every implication. Each antecedent chain concatenates to a directed walk. Acyclicity makes it a path, and uniqueness forces all conjuncts to use the same length. The start predicate is empty. The underlying incidence graph needs more than $d$ axes by construction. Thus the two boundedness answers really differ.

**Why the incidence graphs alone cannot carry this reduction.** On the empty-language side the models above can also be built on *every* oriented forest: an acyclic orientation of a forest has unique directed paths. In fact, even on the nonempty side, if the shortest accepted length is at least two, orienting every forest from one bipartition to the other allows all its incidences. All directed paths then have length at most one, and the same exact path interpretation works. We can enforce this length condition by prepending two terminals instead of one.

Consequently on **both** sides the hereditary closure of the uncoloured subdivision outputs includes every induced sample of a subdivided forest. In the nonempty case it nevertheless has bounded boxicity. It cannot have *any* finite uncoloured forbidden induced basis: every alleged finite basis for it would exclude no eligible forest, contradicting the last assertion of Theorem 5.1. This rules out converting this relational reduction by projecting away its auxiliary bits and compiling exactly that projection. A successful transfer must change the output graphs themselves or use a different reduction.

## 7. What is still required

The results above leave the requested predicate unchanged:

$$
\exists d\ge1\;\forall G\;
\bigl(G\in\operatorname{Forb}_{\mathrm{ind}}(F)\Longrightarrow b(G)\le d\bigr).
$$

A negative resolution still needs an effective construction of an actual finite uncoloured list whose class has a uniform finite budget on one source outcome and arbitrarily high boxicity on the other. Neither the exceptional-vertex construction in §1 nor the repetition operation in §2 can supply the missing amplification. Section 3 resolves the finite-list translation for a potential matrix source problem, but does not resolve that source problem.

A positive resolution still needs an algorithm on the remaining inputs. Both the class and its complement can then contain arbitrarily large ordinary bicliques. For classes excluding an induced matching of some size, §5 reduces the unresolved decision to the split and two-clique matrix inputs. Even the finite matrix decision remains unresolved when all identity matrices are permitted, a complement identity is excluded, both constant squares are unbounded, and entire star forests in at least one specified orientation are permitted. These are necessary conditions for the matrix cases still outside the tests, without an assertion of unboundedness on their conjunction.

Nor does the quantifier form alone imply computable budget extraction from a hypothetical boundedness decider. For comparison, let $f(e,n)$ equal the halting time of program $e$ if it halts within $n$ steps, and zero otherwise. This is computable, and $\sup_n f(e,n)$ is finite for every $e$. A computable upper bound on all these finite suprema would decide halting by running $e$ for that many steps. This is a general computability example, not a reduction to boxicity. An implication for the graph problem needs an additional graph-specific argument.

**Outstanding issues:** the boundedness decision for arbitrary finite forbidden induced lists; and safe budget extraction on all bounded inputs. Neither is marked resolved.

## References

**[Q43]** [Supplied repository analysis, commit b5758a8](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5758a8/docs/research/responses/pending/Q43-analysis.md), especially §9. This is the baseline supplied with the request, not a new result of the present document.

**[E]** Louis Esperet, [*Boxicity of graphs with bounded degree*](https://oc.g-scop.grenoble-inp.fr/esperet/publications/boxicity.pdf), Theorem 1. The stated $\Delta^2+2$ bound follows from its bound $2\lfloor\Delta^2/2\rfloor+2$.

**[CFM]** L. Sunil Chandran, Mathew C. Francis and Rogers Mathew, [*Chordal Bipartite Graphs with High Boxicity*](https://arxiv.org/pdf/0906.0541), arXiv:0906.0541v2, 2009. Theorem 1; §4 and Figure 1; Lemmas 9–10. The $P_9$-free argument in §4.2 above is proved here and is not attributed to this source. No novelty claim is made for that argument.

**[FH]** Stéphane Földes and Peter L. Hammer, [*Split Graphs Having Dilworth Number Two*](https://doi.org/10.4153/CJM-1977-069-1), Canadian Journal of Mathematics 29(3), 1977, pp. 666–672, Theorem 1.
