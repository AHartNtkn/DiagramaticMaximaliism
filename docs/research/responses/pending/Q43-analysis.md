# Q43-request-02 · Uniform boxicity and the finite-list constraint

## Status and scope

The primary question is **not resolved in this document**. No algorithm is proved for deciding, from an arbitrary finite uncoloured forbidden induced list $F$, whether $\operatorname{Forb}_{\mathrm{ind}}(F)$ has bounded boxicity. The reduction in §6 produces finite uncoloured lists with different boundedness answers for the boxicity of a fixed graph decoded from each member. The members themselves have unbounded boxicity on both outcomes. Safe budget extraction on all bounded inputs also remains unresolved.

The baseline is the [supplied repository analysis at commit b5758a8, especially §9](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5758a8/docs/research/responses/pending/Q43-analysis.md). Its periodic-tiling construction has a computable upper bound on both outcomes. Its threshold result therefore does not settle the present question.

The additional results established below are:

1. A fixed number of optional exceptional vertices cannot change whether the class has bounded boxicity.
2. Repetition with cross edges determined by finitely many fixed vertex labels has a boundedness criterion depending only on permitted two-vertex graphs.
3. Finite forbidden bipartite-matrix classes can be translated effectively to finite uncoloured forbidden split-graph classes, preserving boundedness of Ferrers dimension versus boxicity. A second translation to finite graph classes partitionable into two cliques preserves the supremum exactly.
4. Two further explicit finite forbidden lists have unbounded boxicity, including a list defining $3$-sun-free split graphs.
5. The edge-deletion-closed, weakly sparse and complement-weakly-sparse inputs have exact boundedness criteria and computable sufficient budgets. Absence of an eligible forest certifies unboundedness on arbitrary inputs. Matrix criteria cover bounded column size or co-size, exclusion of a constant square, exclusion of an identity matrix, and the star-forest exclusions in Theorem 5.3. On classes excluding an induced matching of some size, the full graph decision is equivalent to the finite-matrix decision.
6. Three explicit graph families decide whether unbounded boxicity has bounded-clique-width witnesses, for every finite input list.
7. For arbitrary finite lists the global boundedness decision reduces to boundedness on permitted prime graphs after the Roberts test. A prime budget transfers effectively to all members.
8. Boundedness on all permitted line graphs is decidable from the original list. The same test decides boundedness on intersection graphs of sets with bounded rank and pair-codegree, including entire diamond-free inputs that exclude an induced star. For complements of bounded-rank intersection graphs, the three tests of Theorem 5.4 are exact, without a pair-codegree assumption. The line graphs also show the limit of testing two homogeneous parts.
9. Every input of at most two forbidden induced graphs has a complete boundedness decision and effective budget extraction (Theorem 5.9).
10. The incidence-graph boundedness decision for forbidden binary structures is undecidable. This persists for ordinary forbidden graph input when measuring the boxicity of a fixed graph interpretation. The bounded projections in the original construction have no finite ordinary forbidden basis.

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

### 3.4 Exact translation to two cliques

There is also an effective reduction from the unrestricted finite matrix decision to finite graph lists whose entire permitted class is partitionable into two cliques. This preserves the supremum of the dimension, including infinity. The partition is unlabelled in the graph input. Unlike split partitions, two partitions into cliques can disagree on arbitrarily many vertices.

Let $L$ be the finite forbidden matrix list and $V_t$ the complement of the $t$ by $t$ identity. If the whole family $V_t$ is permitted, the matrix optimum is infinite. For this decidable branch output the two graphs $\overline{P_3},\overline{K_3}$. Their permitted graphs are the complements of matchings with isolated vertices, all partitionable into two cliques, and the Roberts graphs give infinite supremum. On the other branch choose $t\ge2$ with $V_t$ excluded. A pattern on at most $p$ total row and column vertices in a $V_n$ occurs already in $V_{\max(2,p)}$, by retaining its used indices. Take $p\ge2$ large enough for the entire list, so both branches and the choice of $t$ are effective.

Define $\mathcal T_L$ by the existence of an ordered partition into two cliques whose cross matrix avoids $L$. On this branch the algorithm produces a finite induced basis for **exactly** $\mathcal T_L$. By (5) its budget supremum equals that of the permitted matrices.

Work in the complement $Z$ of the graph being tested. Every passing $Z$ is bipartite and excludes $tK_2$ inducedly, since each edge in an induced matching must straddle the partition, producing $V_t$ in the cross matrix of the original graph. Failure of either structural condition has a bounded certificate. Use the matching itself, or a shortest odd cycle. If this induced cycle has length at least $3t$, it already contains the matching, by using consecutive pairs with a gap between successive pairs. Otherwise its own order is less than $3t$.

Suppose both structural conditions hold. There are at most $t-1$ components containing an edge, and each has diameter less than $3t$: a long shortest path would contain $t$ induced disjoint edges. In each such component the bipartition is unique up to exchange. The isolated vertices of $Z$ are indistinguishable. Keep a set $I$ of at most $2p$ of them, keeping all if there are fewer. Passing with these isolates is equivalent to passing with all of them. Indeed if $2p$ representatives have been retained, one side of a passing partition contains at least $p$ of them. Place all further isolates there. A newly forbidden sample would use at most $p$ vertices and could replace its isolates by distinct retained ones on that side. The reverse implication is heredity.

For a failing graph with this capped isolate set, keep one anchor edge of every nontrivial component. For each of at most $N=2^{t-1}(2p+1)$ assignments of component orientations and a count of isolates on the first side, choose a forbidden-matrix witness on at most $p$ vertices. Use a fixed ordering of $I$ to realize each count. Keep its vertices and, for every nonisolated witness vertex, one shortest path in its component to the first endpoint of its anchor. Together with $I$ and the anchors this uses at most
$$
 M=3t+2p+2(t-1)+Np(3t+1)
$$
vertices. In the induced restriction the retained part of each nontrivial component is connected and still contains its anchor; different components remain disjoint. Its possible orientations are therefore precisely the restrictions of the original choices. Any alleged passing partition can permute its isolates into the fixed order without changing any matrix pattern. It now has one of the enumerated choices, whose forbidden witness is entirely present. This contradiction proves the size bound.

Enumerate all graphs on at most $M$ vertices and output the ones that have no passing two-clique partition, testing by finite enumeration. Heredity and the certificates prove exactness, including lists with a pattern having an empty side. Conversely, given a finite graph specification known to force two cliques, enumerate all ordered partitions of every forbidden graph into two cliques and output their cross matrices. A matrix passes exactly when its two-clique completion passes. Thus finite matrix inputs and finite graph inputs forcing two cliques compute each other's boundedness verdicts and sufficient budgets. In particular the three matrix calls for graph inputs excluding an induced matching can all be replaced by calls on graph inputs forcing two cliques.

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

### 4.5 Which finite lists admit the chordal bipartite witness sequence?

Fix the vertices at odd depth as rows and the vertices at even depth (including the root) as columns of $G_k$. For each side fix independently whether to make it a clique or leave it independent. The following test works for each of the four choices, including $G_k$ itself.

**Proposition 4.5.** Let $p$ be the maximum of one and the orders of the graphs in the forbidden list $F$. The full witness graphs of the chosen type have unbounded boxicity among the permitted graphs exactly when the graph at $k=2p+1$ is permitted. In that case every odd $k\ge1$ is permitted. On the other outcome every permitted full witness has $k<2p+1$, so its maximum budget is computable by finite endpoint-order search, with budget one if there is none.

To see why a single index suffices, consider a rectangle with $u$ rows and $v$ columns. It occurs on the specified sides of some $G_k$ exactly when it has the form
$$
 B(i,j)=[s_i<t_j]\ \lor\ [a_i=b_j].
$$
Here the $s_i,t_j$ are positions in one total order and $a_i,b_j$ are labels in one finite set. For necessity the first term is the cross-arm depth-sum test of §4.2, a Ferrers relation. The second term tests equality of arm labels. The root can be given a fresh label and a position after every row. Ties in the Ferrers threshold can be broken to give distinct positions while retaining its entries.

Conversely, rank all the positions from $1$ to $u+v$. For **every** odd $k\ge 2(u+v)+1$, use a distinct arm per label, placing row $i$ at depth $2s_i-1$ and column $j$ at depth $k+1-2t_j$ on their respective arms. These are valid positive depths of the required parity. At most $u+v$ arms are needed and $((k+1)/2)!+1$ are available. Distinct same-side positions give distinct vertices. On distinct arms the depth sum is $k+2(s_i-t_j)$, which is at most $k$ exactly when $s_i<t_j$. On a common arm the two depths differ by at most $k$ and have opposite parity, so the vertices are adjacent. This proves the rectangle assertion, including the empty rectangle by restriction.

For an ordinary forbidden graph enumerate its ordered vertex partitions into the two prescribed side types and apply the rectangle assertion to the cross entries. Equivalently one may enumerate all orders and all label partitions on these vertices, without constructing the factorial-size host. A forbidden graph occurring at any index thus occurs at every odd index at least $2p+1$. This proves the cutoff on both outcomes. On the all-permitted outcome (10) and the two one-sided interval extensions give unbounded boxicity for each choice of side types.

**What the interval orders detect.** The reflexive interval-order rectangles $\mathcal I$ in §5 are exactly the same formula when each label is used at most once on each side. Indeed the equality term then contributes a matching to the Ferrers relation. Conversely a matching of added entries can be assigned shared labels, with private labels for all other vertices. It follows that whenever a finite list permits the entire full witness sequence, it also permits every corresponding completion of these interval-order rectangles. They already have unbounded boxicity: their Ferrers dimensions are unbounded by the interval-order theorem in §5, and any completed graph with $d$ axes gives at most $2d$ Ferrers factors for its cross matrix.

The converse fails even for bipartite witnesses. Take the single forbidden graph $C_4+C_4$. Its matrix on any independent bipartition consists, up to permutations, of two full $2$ by $2$ diagonal blocks with zero off-blocks. This rectangle occurs with two arm labels and an empty threshold relation. It cannot belong to $\mathcal I$: after deleting any matching of ones, every row still has a one, and rows from different blocks have disjoint supports, contradicting nestedness. Thus every sufficiently large full $G_k$ is excluded, while its permitted induced subgraphs still have unbounded boxicity as $k$ varies. In fact every bipartite interval-order witness embeds by the depth construction and avoids $C_4+C_4$ by the block argument. The cutoff decides the question for full members of the sequence. Boundedness over all permitted induced subgraphs involves a different quantifier.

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

### Which finite specifications have unboundedness witnesses of bounded clique-width?

There is an unconditional decision on the original graph input for the following quantifier order:
$$
\exists k\ \forall d\ \exists G\in\operatorname{Forb}_{\rm ind}(F):
\quad \operatorname{cw}(G)\le k\quad\hbox{and}\quad b(G)>d .
$$
Here clique-width is the number of labels needed to build a graph by disjoint union, relabelling and adding all edges between two distinct labels. For $a,b\in\{0,1\}$, let $C_n^{ab}$ have sides $x_1,\ldots,x_n$ and $y_1,\ldots,y_n$, each a clique if its bit is one and independent otherwise, and all cross edges except $x_i y_i$. Exchange of the sides gives three families.

**Theorem 5.4.** The displayed predicate holds exactly when at least one of the three whole families is permitted. Four labels suffice for its witnesses. If each family has an excluded member, there is an effective function $H(F,k)$ such that every permitted graph of clique-width at most $k$ has boxicity at most $H(F,k)$. In particular this decides boxicity boundedness on all inputs promised to have bounded clique-width, even without a supplied width bound. Numerically evaluating $H$ requires a width bound.

**Finite test and witnesses.** Put $s=\max(2,\max_{H\in F}|V(H)|)$, using two for the empty list. A pattern on at most $s$ vertices uses at most $s$ matched indices. Thus a family is permitted in full exactly when $C_s^{ab}$ is permitted. In that case $C_{2d+1}^{ab}$ needs more than $d$ axes by the two orientations of a separated diagonal pair (§2). To maintain old sides of the family use two labels. Introduce a new matched pair with two fresh labels, join each fresh vertex to the old opposite label and to its own old label when that side is a clique, then relabel both into the old sides. This uses four labels for every $n$.

**Bound when all three tests fail.** From $G$ form the height-two poset with a lower copy $x^-$ and an upper copy $x^+$ of each vertex, with $x^-<y^+$ exactly if $x=y$ or $xy$ is an edge. Every realizer of this poset gives a box representation of $G$: on each linear extension use the closed interval from $x^-$ to $x^+$. A nonedge is separated on an extension reversing $x^-<y^+$, and the two forced cross comparisons make every edge intersect on every axis. This is the extended double cover construction. [Adiga, Bhowmick and Chandran, *Boxicity and Poset Dimension*](https://arxiv.org/abs/1003.2357).

A $k$-label expression for $G$ gives a directed clique-width expression with $2k$ labels for the strict poset relation. Replace each singleton leaf by its lower and upper vertices joined upwards inside that leaf. Carry out each relabelling on both types and each label join by the two corresponding lower-to-upper joins. The constructive clique-width/NLC-width comparison and Theorem 8 of Joret, Micek, Pilipczuk and Walczak supply a computable dimension bound $D(k,q)$ if this poset omits the standard example of size $q$. Their proof computes the split order in Lemma 15 and then the dimension bound in Lemma 11. [*Cliquewidth and dimension*, §§2–4](https://arxiv.org/pdf/2308.11950).

Take $q=3R_4(s)$ where $R_4(s)$ is an effective four-colour clique Ramsey bound. A standard example of that size gives lower vertices $x_i^-$ and upper vertices $y_i^+$ in the indicated layers, since each has a strict comparison. Its diagonal incomparabilities give $x_i\ne y_i$ and $x_iy_i$ a nonedge. The two lists are individually injective. Join two indices when $x_i=y_j$ or $x_j=y_i$. This identification graph has degree at most two. One of its three colour classes retains at least $R_4(s)$ indices on which the underlying vertex lists are disjoint. Now all off-diagonal cross comparisons give actual edges of $G$. Colour an index pair by the two adjacency bits within the two lists. A homogeneous $s$-set induces precisely one of the three excluded $C_s^{ab}$, a contradiction. Thus $H(F,k)=\max(1,D(k,q))$ works.

The bounded-width witness test cannot decide Q43 by itself. For example, forbid $K_3$ and $C_4$. This excludes all three size-four completions, yet every sufficiently high-girth subdivision from Theorem 5.1 is permitted. On this input every sequence with boxicity tending to infinity must also have clique-width tending to infinity. More generally, a proposed undecidability reduction whose unbounded outputs always have bounded-clique-width witnesses would be decided by the three tests above, even if the proposed width could depend noncomputably on the source input.

### Reduction of the unrestricted decision to prime graphs

A *module* of $G$ is a set such that each vertex outside the set is adjacent to all of it or to none of it. Call $G$ prime if it has no module of size between two and $|G|-1$. Put $R_j=\overline{jK_2}$ and let $r(G)$ be the largest $j$ for which $G$ contains an induced $R_j$, with value zero on cliques.

**Theorem 5.5.** For every finite induced specification, the entire class has bounded boxicity if and only if it excludes some $R_j$ and its permitted prime graphs have bounded boxicity. Given a sufficient budget $p$ for the prime members and an excluded $R_j$, a sufficient budget for the whole class is computable from these data and $F$.

The forward implication follows from heredity and $b(R_j)=j$. We first check an issue with the converse: the colouring bound used below needs an excluded forest. If $F$ contains no forest, prime members themselves have unbounded boxicity. Take a high-girth subdivision from §5 with boxicity greater than a specified $d$ and girth above $\max(4,\max_{H\in F}|H|)$, with the maximum over an empty list taken as zero. One connected component still needs more than $d$ axes because drawings of distinct components can be placed in disjoint ranges. Attach to each vertex of that component a fresh cycle longer than the girth threshold, identifying only one cycle vertex with that vertex. This preserves the component inducedly, preserves the girth threshold, and gives a connected graph with minimum degree at least two. It is permitted, since all forbidden-size samples are forests. It is prime: any proper nonempty module has an outside neighbour by connectivity, so it must be independent by triangle-freeness. Two vertices in it would have the same at least two neighbours, giving a four-cycle. This proves the assertion.

Now take an excluded forest $S\in F$ and suppose all permitted primes have boxicity at most $p\ge1$. Empty $S$ gives the empty class immediately. Let $c(t)$ be an effective bound on the chromatic number of $S$-free graphs of boxicity at most $p$ and clique number at most $t$. Davies and Yuditsky prove precisely this with explicit bounds. To apply their full-tree bound, embed $S$ inducedly in a finite rooted tree of constant branching and height (join components with extra vertices and complete the branches). Excluding $S$ then excludes that tree. [Davies and Yuditsky, *Polynomial Gyárfás–Sumner conjecture for graphs of bounded boxicity*, Theorems 1.1 and 3.3](https://igt.centre-mersenne.org/item/10.5802/igt.17.pdf).

Use the nondecreasing budgets
$$
h(0)=1,\qquad h(t)=p+\max(1,c(t))h(t-1)\quad(t\ge1).
$$
We prove $b(G)\le h(r(G))$ by induction on $(r(G),|V(G)|)$ in lexicographic order. Rank zero means a clique. For all other graphs with at least two vertices, express $G$ by substituting nonempty blocks $G_i$ into a prime quotient $Q$ on at least two vertices: between two blocks all edges are present precisely when the corresponding indices are adjacent. To obtain such a partition, start with singleton blocks. As long as the current quotient has a nontrivial proper module, coalesce its blocks. Uniformity of the external adjacencies preserves the partition property. There are always at least two blocks and the final quotient is prime. One representative per block realizes $Q$ inducedly, so $b(Q)\le p$, and every $G_i$ is permitted and smaller than $G$.

Write $t=r(G)$. If $r(G_i)=t$, all vertices outside $G_i$ adjacent to it form a clique: a nonedge among them would join to an induced $R_t$ inside and give $R_{t+1}$. In particular distinct rank-$t$ blocks are anticomplete. Among the quotient indices of blocks with $0<r(G_i)<t$, every clique has size at most $t$: choose one nonedge in each block to obtain an induced complement of a matching. This quotient subgraph is $S$-free and has boxicity at most $p$. Colour it with at most $c(t)$ colours.

Temporarily contract each rank-$t$ block to one vertex. Draw this intermediate graph as follows. On $p$ quotient axes duplicate each index's intervals for its entire current block. This realizes all adjacencies between blocks. A block of rank zero is already a clique. For each colour use $h(t-1)$ additional axes for the internal layouts of the lower positive-rank blocks of that colour, padding smaller layouts. Give all other vertices enclosing intervals on these axes. Same-colour blocks are anticomplete and were separated on the quotient axes, so their layouts can use the same coordinates. This gives at most $h(t)$ axes. Each temporarily contracted vertex has a clique neighbourhood, and these contracted vertices are mutually nonadjacent.

To complete the proof, the following geometric fact permits restoration on the **same** $h(t)$ axes. In a finite box drawing, a vertex with clique neighbourhood has a common point in the boxes of its closed neighbourhood, by interval Helly on each axis. Enlarge every interval on each axis by a sufficiently small positive rational amount so that all strictly separated pairs on that axis remain separated. The common intersection now has interior. Within it choose a small rational product of intervals with interior and place a scaled copy of the substituting graph's drawing. Every neighbour meets every new box, and every nonneighbour remains separated from all of them. This works simultaneously at mutually nonadjacent vertices, whose enlarged original boxes are disjoint. The induction on size supplies $h(t)$-axis drawings of all rank-$t$ blocks. Thus restoration proves the induction step even along arbitrarily long chains of rank-preserving substitutions. When $R_j$ is excluded, $h(j-1)$ suffices.

Thus a prime-member decision procedure on finite lists would give the full Q43 decision procedure after the computable Roberts test. The theorem alone gives no prime-member verdict on inputs admitting all Roberts graphs. In particular, attempts to obtain undecidability only from the depth or variety of substitutions of uniformly bounded-dimensional prime members would already be decided by the Roberts test.

### Deciding the line-graph witnesses and testing the limit of the matrix reduction

The three matrix calls in §5 used a partition into boundedly many homogeneous parts. Simply testing *all* two-homogeneous-part members without that hypothesis would miss a whole source of unboundedness.

**Theorem 5.6.** For an arbitrary finite list $F$, one can decide whether its permitted **line graphs** have bounded boxicity, and compute a sufficient budget if they do. Form a finite list $\mathcal H$ by taking for each $H\in F$ every simple graph $P$ without isolated vertices whose line graph is $H$. Enumerate up to $2|V(H)|$ vertices and exactly $|V(H)|$ edges. The answer is bounded precisely when $\mathcal H$ contains an eligible forest in the sense of Theorem 5.1.

Indeed $L(J)$ is permitted precisely when $J$ omits every member of $\mathcal H$ as an ordinary subgraph: an induced subgraph of $L(J)$ selects an arbitrary subset of the root edges. The empty forbidden graph gives budget one. If the root list contains an eligible forest, the proof of Theorem 5.1 gives an effective bound on the acyclic chromatic number of all permitted roots. Separation dimension $\pi(J)$ counts permutations of the vertices that separate every two disjoint edges, meaning that both ends of one precede both ends of the other in some permutation. It equals the boxicity of $L(J)$ up to the convention of charging at least one axis. An explicit function of the acyclic chromatic number bounds separation dimension, proving sufficiency. [Basavaraju et al., *Boxicity and separation dimension*, Theorems 1 and 7](https://arxiv.org/pdf/1404.4486).

For necessity we prove that for every $d,g$ there is a graph $J$ of girth greater than $g$ with $\pi(I(J))>d$. This assertion concerns **the line graph of the subdivision**, whereas Theorem 5.1 concerned the subdivision itself. Start with a fixed simple graph $K$ with $\pi(I(K))>2d$; a sufficiently large complete graph works by Alon et al. Since permutations are finite it could also be found by enumeration. [Alon et al., *Separation Dimension and Sparsity*, Theorem 1.5](https://web.math.princeton.edu/~nalon/PDFS/sdsparse1.pdf).

Put $k=|V(K)|$ and replace each vertex with an independent group of $n$ vertices. Only allow edges across pairs of groups corresponding to edges of $K$. Fix $c>0$ sufficiently small, for example $c=2^{-d\binom{k}{2}-3}$. There exists a subgraph $J$ of this blow-up of girth greater than $g$, with at least $n/2$ vertices in each group, such that all two subsets of size at least $cn$ in any permitted group pair have an edge between them. To see this, choose the allowed edges independently with probability $n^{-1+1/(2\max(3,g))}$. A fixed pair of subsets of size at least $cn$ is empty with probability at most $\exp(-c^2n^{1+1/(2\max(3,g))})$ and there are at most $k^2 4^n$ such pairs. The expected number of cycles of length at most $g$ is $O_{k,g}(\sqrt n)$. With positive probability the subset condition holds and fewer than $n/2$ cycles are short. One vertex per short cycle suffices, and the subset condition persists on the retained vertices.

Suppose $d$ permutations separate $I(J)$. In every old group retain a subset of at least $cn$ vertices such that on **each** permutation the retained ranges of any two groups are disjoint. For a single permutation and two equal-sized subsets of size $m$, the first $m$ elements of their ordered union contain at least half of one subset, while the last $m$ contain at least half of the other. Keep these separated halves, rounding down, and trim the other groups to the same size. Iterate over the $d\binom{k}{2}$ requirements, starting with $\lfloor n/2\rfloor$ per group. The stated $c$ suffices for large $n$. For each edge $e=ij$ of $K$ select one actual edge between the two retained groups and denote its subdivision vertex by $z_e$. Choices for different group pairs give distinct subdivision vertices.

Compress each of the $d$ permutations to **two** orders of $V(I(K))$. Keep each template subdivision vertex at the position of its $z_e$. In the first order put every original index at the first retained position of its group; in the second put all original indices at their last retained positions. Consider disjoint template incidence edges $(i,e),(j,f)$, so $i\ne j$ and $e\ne f$. Their chosen representatives in $I(J)$ are disjoint and are separated in some permutation, say the first edge precedes the second. Group $i$ then precedes group $j$, and $z_e$ precedes $z_f$. If $z_e$ precedes the first position of group $j$, the first compressed order still separates: the first position of group $i$ precedes $z_f$ because the original selected endpoint did. Otherwise $z_e$ is within group $j$'s range and precedes its last position, while $z_f$ follows the entire range of group $i$. The last-position order separates. Interchange the edges for the opposite orientation. Thus $2d$ orders separate $I(K)$, contradicting its choice.

Now take $g$ larger than the order of every root obstruction. Every sample of that size in $I(J)$, even after deleting edges, is an eligible forest (the subdivision side has degree at most two). If $\mathcal H$ contains none, $L(I(J))$ is permitted and needs more than $d$ axes. This proves the theorem. In particular, the line-graph family supplies a necessary finite-list test on the full Q43 input.

To see the limit of checking homogeneous pairs, take the finite list defining all line graphs of simple graphs. They have unbounded boxicity by Theorem 5.6. Yet every member partitioned into **two** homogeneous parts has boxicity at most eight. In the root graph an independent part is a matching; a clique of edges lies in a star or has size at most three (the triangle case). A cross matrix with a side of size at most three takes at most three Ferrers factors by retaining one row or column at a time. For two matchings every row and column has at most two ones. For a star versus a matching, at most one matching edge uses the centre and gives a full column. Among the rest, row and column degrees are at most two. For two stars with a common centre the cross matrix is full. With distinct centres, the possible edge joining the centres gives a full row or column, and the remaining cross graph is a matching. Full rows or columns are free in Ferrers factors. For the remaining matrices of maximum degree two, colour rows that share a one differently: their conflict graph has maximum degree two and three colours suffice. The two row orders per colour from §5 give six Ferrers factors. Make the two sides cliques on those six axes, and separate independent parts on at most two more axes. Thus a uniform bound on all three homogeneous pair types does not imply a bound on the whole class. [Beineke, *Characterizations of derived graphs*](https://doi.org/10.1016/S0021-9800(70)80019-9).

### Which set intersection representations can witness unboundedness?

For a family of finite sets, its intersection graph has one vertex per set, with an edge when two sets meet. Its *rank* is the largest set size. Its *pair-codegree* is the largest number of sets containing the same two distinct points. Repeated sets may be indexed separately.

**Theorem 5.7.** Fix any rank bound $k\ge2$ and pair-codegree bound $\lambda\ge1$. For every finite input $F$, the permitted intersection graphs with these bounds have bounded boxicity **exactly when the permitted line graphs have bounded boxicity**. The decision is independent of $k,\lambda$. The positive budget is computable from $F,k,\lambda$. In particular the line-graph test decides the existential witness question in which both representation bounds may be chosen after seeing $F$ and must then serve all witness sizes.

Every simple line graph has such a representation on the endpoints of its root edges. For the other direction, Theorem 5.6 supplies an eligible forest $T$ without isolated vertices with $L(T)\in F$. The empty forbidden graph is immediate, so take $T$ with at least one edge. Fix a forest $P_0$ such that $T$ embeds as an ordinary subgraph of $I(P_0)$. Enlarge $T$ to a finite tree $U$ containing it as an ordinary subgraph. For any permitted represented graph $G$, form the graph $P$ of its ground points, joining two points if some representing set contains both. We first bound the acyclic chromatic number of $P$.

**Bounding the number of incidences at nonmaximum points.** Put $a=k\lambda(k|E(U)|+2)$. If $P[X]$ has minimum degree greater than $a$, grow a copy of $U$ on points of $X$, using one representing set per tree edge. At a current parent $u$, forbid every previously used point other than $u$, including the extra points of the sets already chosen. There are at most $k|E(U)|+1$ such points. Each eliminates at most $\lambda$ sets containing $u$, hence at most $k\lambda$ candidate neighbours of $u$ in $X$. A remaining neighbour and a set witnessing it extend the tree. The new set meets the previously used points exactly at its parent. Consequently the intersection graph on the selected sets is precisely $L(U)$, which contains $L(T)$ inducedly by selecting its edges. This contradiction proves $a$-degeneracy. Fix a point order with at most $a$ larger neighbours per point. A point occurs in at most $a\lambda$ sets where it is not the maximum, since each such set also contains a larger neighbour.

**Bounding pairs with a common smaller neighbour.** Orient the edges of $P$ from larger to smaller. The indegree is at most $a$. Form $K$ by adding edges between any two inneighbours of one point. Properly colour $P$ with $a+1$ colours. For any set $X$ of one colour, assign each edge of $K[X]$ to one common smaller neighbour $w$. Split the edges into at most $c=\binom a2$ batches in which the assigned points are distinct. Fix one batch. For a pair $xy$ assigned to $w$, take sets $A\supseteq\{x,w\}$ and $B\supseteq\{y,w\}$. Because $X$ is independent in $P$, these are distinct and each contains only its own endpoint in $X$.

Discard pairs for which either chosen set does not have its endpoint in $X$ as maximum. This removes at most $ka\lambda|X|$ pairs: each endpoint is nonmaximum in at most $a\lambda$ sets, and a given set can serve at most $k$ different witnesses in this batch. In the remaining pairs every point outside $X$ in either set is nonmaximum. Each such point therefore occurs in at most $ka\lambda$ remaining pairs. Join two pairs in a conflict graph if their chosen sets share any point outside $X$. Its maximum degree is at most $2k^2a\lambda$. Greedy colouring partitions the remaining pairs into at most $b=2k^2a\lambda+1$ groups.

In one group let $J$ be the graph of its pairs on $X$. The intersection graph of their chosen sets is **exactly $L(I(J))$**. The two sets of a pair meet at their witness. Sets of distinct pairs can meet only at a common endpoint in $X$, and they meet there precisely when both correspond to that endpoint. All chosen sets are distinct, since reusing a set across pairs would repeat a point outside $X$. Thus $J$ cannot contain $P_0$ as an ordinary subgraph. That would give $I(P_0)$, then $T$, as ordinary subgraphs of $I(J)$ and hence $L(T)$ induced in $G$. Greedy forest embedding gives $|E(J)|\le |V(P_0)|\,|X|$. Summing over the groups, discards and batches gives
$$
 |E(K[X])|\le c\bigl(ka\lambda+b|V(P_0)|\bigr)|X|.
$$
Refine each original colour by greedy degeneracy colouring on that colour's vertices in $K$, using disjoint palettes. This gives $q=(a+1)(2c(ka\lambda+b|V(P_0)|)+1)$ colours proper on $K$. A bichromatic cycle in $P$ would have a smallest point whose two cycle neighbours receive the same colour and are adjacent in $K$. Thus this is an acyclic colouring of $P$.

**Representing the intersection graph of cliques in an acyclically coloured graph.** We give this last step for any $q$-acyclically coloured graph $P$ and any indexed family of its cliques. In each two-colour forest root its components and record the depth of each point modulo three. Refine the colour of a point by its $q-1$ depth residues, one for each other colour. There are at most $s=q3^{q-1}$ refined colours. Each two refined colours induce a star forest. Indeed, on a path of length three with alternating refined colours, each distance-two pair would have equal depth modulo three in the corresponding original forest. Their depths differ by at most two, hence are equal. Each middle vertex would then be the parent of the other.

In each two-refined-colour star forest orient edges from leaves to the centre, choosing one orientation on a single-edge component. From any point there is at most one outgoing edge to each other refined colour. Give a point a label consisting of its refined colour and the set of refined colours to which it has an outgoing edge. Partition the nonempty representing cliques by their sets of labels. A clique has at most one point of each refined colour. There are at most $z=(1+2^{s-1})^s$ types, including a spare type for empty sets.

Fix two nonempty types, possibly the same. Call a refined colour attainable if some pair of cliques of those types shares its point of that colour. Allow the same clique in the pair. If no colour is attainable, the two types have no intersections. Otherwise orient the complete graph on attainable colours as follows. For $i,j$ the orientation of their edge in either clique is recorded by its label at $i$. Attainability of $i$ implies that label agrees across the two types. Thus both types give the same orientation. If $i$ points to $j$, agreement on the point of colour $i$ forces agreement on the point of colour $j$, since there is at most one outgoing neighbour of that colour. Every finite tournament has a vertex reachable from every vertex: its strongly connected components are totally ordered and one can take a vertex of the last component. For such a colour $j$, two cliques of the given types intersect exactly when their points of colour $j$ agree.

Inside each type, equality of a single point gives disjoint cliques, realized on one axis by assigning distinct positions to distinct points. Empty sets are isolated and can each receive a private position on their type axis. Across two types, equality of their selected points takes two axes: rank the points by distinct integers in $[0,M]$, assign intervals $[0,r]$ on one side and $[r,M]$ on the other, then interchange the interval directions on the second axis. This tests equality and makes each side a clique on both axes. For a pair of types with no intersections, give their sides two distinct positions on one axis. Use enclosing intervals for all unrelated types on every axis. This proves a sufficient budget of $z+2\binom z2$, entirely effective. Applying it to the representing sets, which are cliques in $P$, completes the proof.

**A recognizable graph input and two boundary cases.** If the input excludes the diamond ($K_4$ minus an edge) and some induced star $K_{1,t}$, Theorem 5.7 decides boundedness on the entire class and computes a safe budget. In a diamond-free graph the neighbourhood of any vertex is a disjoint union of cliques, since an induced three-vertex path in it completes a diamond. The maximal cliques through the vertex correspond to those components, with a singleton for an isolated vertex. There are fewer than $t$ components. Distinct maximal cliques share at most one vertex: two common vertices and a nonadjacent pair from their differences would induce a diamond, and such a pair exists by maximality. Represent each vertex by the set of maximal cliques containing it. This has rank at most $\max(2,t)$ and pair-codegree at most one. Both exclusions are decidable from $F$ by direct induced containment in the diamond and in a star with at least as many leaves as the largest input order.

Neither representation bound can be discarded from Theorem 5.7. With unbounded rank, every triangle-free graph has a pair-codegree-one representation by the sets of edges incident to its vertices. The input forbidding $K_3,C_4$ admits high-boxicity subdivisions from Theorem 5.1, while its line graphs have maximum degree at most two because their roots are triangle-free and have maximum degree at most two. With unbounded pair-codegree, use the finite list defining split graphs. For a simple graph $J$ represent each vertex $u$ by $\{u\}$ and each edge $uv$ by $\{*,u,v\}$ with $*$ fresh. This is a rank-three split graph with the incidence matrix of $J$ across its parts. Its boxicity is unbounded as $J$ varies, by the dimension bound for incidence matrices in §5 and the two one-sided extensions. Yet the line graphs in the split class have bounded boxicity by Theorem 5.6: $2K_2$ is a forbidden graph and is the line graph of an eligible forest of two disjoint two-edge paths.

### Complements of bounded-rank intersection graphs

**Theorem 5.8.** Fix $k\ge2$. For every finite input $F$, the permitted graphs whose **complements** admit set intersection representations of rank at most $k$ have unbounded boxicity exactly when $F$ permits an entire family $C_n^{ab}$ from Theorem 5.4. On the bounded side one can compute a budget from $F,k$. This conclusion requires no pair-codegree bound. In fact the graphs on the bounded side have a bounded number of twin classes.

For necessity of the three exclusions, the complement of each $C_n^{ab}$ has two homogeneous sides and a matching across them. Give both endpoints of matched pair $i$ a point $p_i$ exclusive to that pair, and add a common point private to each side which is a clique. These sets have rank at most two. Theorem 5.4 gives unbounded boxicity of each full family. Conversely suppose that $C_s^{ab}$ is excluded in all three cases, for some common $s\ge2$ computable as in Theorem 5.4. Write $H=\overline G$ for a represented complement. Vertices are twins when they have identical adjacency to every third vertex. This is an equivalence relation: transitivity for three distinct vertices follows since the two twin conditions force all three mutual adjacency bits equal. Each class is homogeneous internally and adjacency between two classes is constant.

We give a quantitative bound. Let $R(n)$ be an effective two-colour clique Ramsey bound, $r=R(s)$, $m=2+(2k-1)r$, $h=R(1+k!(m-1)^k)$. If $H$ has at least $h$ twin classes, choose one representative per class. Ramsey gives a homogeneous set $A$ of $1+k!(m-1)^k$ representatives. Each two vertices of $A$ must be distinguished by a vertex **outside** $A$: every third vertex in $A$ sees both in the same way. In particular their representing sets are distinct.

Among the sets for $A$ there are $m$ forming a sunflower, so their pairwise intersections are one common core and their remaining petals are pairwise disjoint. To verify the bound, pad the sets to size $k$ with private points. For a family of distinct $k$-sets of size greater than $k!(m-1)^k$, either there are $m$ disjoint sets, or the union of a maximal disjoint subfamily has at most $k(m-1)$ points and hits every set. Some point belongs to more than $(k-1)!(m-1)^{k-1}$ sets. Remove it from those sets and induct, restoring it to the core. At size zero the claimed strict bound cannot occur. Padding does not affect intersections with any other vertex.

Among these $m$ rows, at most one meets no external vertex except through the core. Indeed, two such rows would agree on all vertices outside $A$. For each remaining row $i$, choose a vertex outside $A$ whose set misses the core and meets its petal. Direct an arc $i\to j$ for $j\ne i$ if this chosen vertex also meets petal $j$. Its set has at most $k$ points and the petals are disjoint, so the outdegree is at most $k-1$. The underlying graph of the arcs is $(2k-2)$-degenerate by counting edges on every subset. At least $r$ rows lie in one independent set. The chosen outside vertices for these rows are distinct, with exactly the matched adjacencies across the two lists in $H$. Apply Ramsey to the outside list and retain $s$ matched pairs with homogeneous outside vertices. The rows were already homogeneous. Complementing now gives an induced $C_s^{ab}$ in $G$, a contradiction.

Thus fewer than $h$ twin classes suffice in $G$ as well. Realize each independent class internally by one axis, and each nonadjacent pair of classes by an axis assigning the two classes disjoint points. Give all unrelated classes enclosing intervals. This gives the effective budget $h+\binom h2$. The theorem also decides whether some fixed but unspecified complement rank can witness unboundedness on a given input: rank two already supplies all positive witnesses. For rank one alone the complements are complete multipartite graphs, whose only source of unbounded boxicity is an unbounded number of parts of size at least two, detected by the Roberts family.

### A complete decision for two forbidden induced graphs

**Theorem 5.9.** For every list of at most two finite graphs, boundedness is decidable and a sufficient budget is computable on every bounded input. The orders of the two forbidden graphs are unrestricted.

Use the empty-list and single-graph decisions in the round-01 response. For a pair, first return budget one if either pattern embeds inducedly in $P_3$. Next apply the necessary tests from Theorems 5.1, 5.4 and 5.6: the list must contain an eligible forest, exclude a member of each of the three completed co-matching families, and bound the permitted line graphs. Each failed test supplies unbounded witnesses. After these tests the two patterns must be a forest $S$ and a graph $R$ obtained by removing a matching of size $m$ from a clique on $2m+s$ vertices. Here $s$ counts the vertices incident with no missing edge. Indeed a forbidden pattern must occur in a Roberts graph. The only forests that can do so are induced subgraphs of $P_3$, already handled. Write $P_j$ for the path on $j$ vertices and $+$ for disjoint union.

The following table applies **after the necessary tests**. The proof below establishes that its rows exhaust the surviving pairs. The conditions in the last column are exact.

| Roberts pattern $R$ | Forest $S$ | Boundedness |
|---|---|---|
| Clique ($m=0$) | Any surviving $S$ | Bounded |
| $m\ge1$ | Induced subgraph of $P_4$ | Bounded |
| $m\ge1$ | $P_5$ or $2K_2$ | Bounded precisely for $R$ equal to the diamond |
| $m\ge1$ | $P_3+K_1$ or an independent set of size at least three | Bounded precisely for $m=1$, or for $m=2$ and $s\le1$ |

**Why the table is exhaustive.** In a bipartite co-matching, an induced forest with at most one vertex on one side is an induced subgraph of a star plus an isolated vertex (with the star taken large enough). If both sides have at least three vertices, the selected $3$ by $3$ rectangle has at least six edges and hence a cycle. With two vertices on the smaller side, four on the larger side already give two common neighbours and a four-cycle. In a $2$ by $3$ rectangle, acyclicity requires both possible missing matches, giving $P_5$. The acyclic $2$ by $2$ possibilities also occur in $P_5$. In particular, for a clique $R$ of size at least three, the bipartite co-matching test forces $S$ to occur in $P_5$ or in a star plus an isolated vertex.

Now let $m\ge1$. The graph $R$ cannot be the line graph of a forest. For $m\ge2$ it contains $C_4$, and for $m=1$ it contains the diamond unless $R$ embeds in $P_3$. A forest's line graph is chordal and diamond-free: its maximal nonsingleton cliques are stars of edges at a common endpoint, meeting in at most one edge, and an induced cycle of length at least four would give a cycle in the root. Thus the line-graph test requires $S$ to be a line graph of a forest. Since $S$ itself is acyclic and line graphs are claw-free, it is a disjoint union of paths. When $R$ contains a triangle it cannot occur in the bipartite co-matching, so the preceding rectangle count makes $S$ independent or an induced subgraph of $P_5$ (a linear subforest of a star plus one isolate with at least one edge fits in $P_5$). The only remaining triangle-free $R$ is $C_4$. It cannot occur in a split graph, so now $S$ must occur in a split co-matching. If a linear forest in that graph selects two clique vertices, each selected independent vertex must miss one of the two to avoid a triangle. There are at most two such vertices, and the result embeds in $P_4$. With one clique vertex the result is a linear subforest of a star plus one isolate, and with none it is independent. Finally the induced subgraphs of $P_5$ with an edge which do not occur in $P_4$ are exactly $2K_2$, $P_3+K_1$ and $P_5$.

**Clique case.** The clique number is bounded by $|R|-1$. If $S$ embeds in $P_5$, the chromatic number is effectively bounded by the induced-path colouring bound. In a connected bipartite $P_5$-free graph the cross matrix is Ferrers: two incomparable rows would give two induced disjoint edges. A shortest path joining those edges, extended by the unused endpoint of each edge, is induced and has at least five vertices. There are no chords to the first or last interior neighbour by bipartiteness, and any other such chord would shorten the connecting path. Each bipartite component therefore needs at most three axes by (5) and one separating axis for each independent side. Disjoint components reuse these axes in disjoint ranges. Thus every matrix between two independent colour classes has Ferrers dimension at most six by the two one-sided extensions.

If $S$ embeds in $K_{1,l}+K_1$, take $l\ge2$. Nonneighbours of a vertex $v$ induce a $K_{1,l}$-free graph. With clique number bounded by $w$, this graph has maximum degree less than the Ramsey number $R(l,w+1)$: the neighbourhood of a high-degree vertex contains $l$ independent leaves or a forbidden clique. The neighbours of $v$ have clique number at most $w-1$. Colour these three sets (including $v$ itself) separately and induct on $w$, giving a computable colour bound. In any bipartite graph on two independent colour classes, a row with at least $l$ ones must be full, since one zero column would supply the isolated vertex alongside the star. The same holds for columns. Set aside full lines. The residual matrix has row and column size at most $l-1$, thus bounded Ferrers dimension: greedily colour rows sharing a one differently with at most $1+l^2$ colours, then use the two row orders per colour in §5. Full rows and columns extend the factors with ones. In either case, if $q$ colours suffice and each two-colour matrix needs at most $h$ factors, $q+h\binom q2$ axes suffice for the original graph by padding the pair layouts and separating each independent colour internally. The induced-path bound used here and below is $\chi(G)\le(t-1)^{\omega(G)-1}$ for nonempty $P_t$-free graphs, $t\ge3$. [Gyárfás, path bound as stated with its constructive form](https://web.math.princeton.edu/~mchudnov/P7_free_bnd_clique_number.pdf).

**The $P_4$, $P_5$ and $2K_2$ cases.** For $S$ induced in $P_4$ the class consists of cographs excluding a Roberts graph, and the round-01 cograph formula supplies the budget. Both $P_5$ and $2K_2$ are absent from all split graphs. If $m\ge2$ then $R$ contains $C_4$, so the entire split class is permitted. For $m=1,s\ge3$, take the split graph with the vertices of a simple graph $J$ as a clique and its edges as independent vertices, with the incidence cross matrix. A nonadjacent pair has at least one edge-vertex, whose total degree is two. The pair cannot have $s$ common clique neighbours, so $R$ is absent. The large-girth witnesses of Theorem 5.1 give unbounded Ferrers dimension for these incidence matrices and hence unbounded boxicity by (5).

There remains $m=1,s=2$, the diamond. A $2K_2$-free graph is $P_5$-free. The $(P_5,\mathrm{diamond})$-free graphs have clique-width at most nine: their prime graphs are matched co-bipartite graphs, thin spiders, enhanced bipartite chain graphs or graphs of order at most nine. The first three families have width at most four, and the width of a graph is bounded by the maximum width of its prime induced subgraphs (allow two labels for trivial cases). Theorem 5.4 now supplies its effective budget $H(F,9)$ since the co-matching tests passed. [Brandstädt's structure theorem](https://www.sciencedirect.com/science/article/pii/S0166218X0300266X) · [Brandstädt, Dragan, Le and Mosca, Theorem 11 and Propositions 1–2](https://www.cs.kent.edu/~dragan/TCS-CW.pdf).

**The independent-set and $P_3+K_1$ cases.** It suffices to bound the permitted graphs partitionable into two cliques. Indeed $\bar G$ excludes an induced matching of size $m+s$, because such a matching contains $mK_2+sK_1=\bar R$. Hence $\bar G$ excludes $P_{3(m+s)}$. When $S$ is independent, $\bar G$ also has bounded clique number and the induced-path bound partitions $G$ into computably many cliques. Bounded budgets for pairs of these cliques combine by (5) and padding. When $S=P_3+K_1$, its complement is the paw. By Olariu's theorem every component of the paw-free $\bar G$ is triangle-free or complete multipartite. The former again have a computable colour bound by the induced-path bound. The complements of the latter are cluster graphs with budget one. The factors in $G$ corresponding to complement components are completely joined. There are fewer than $m+s$ nonclique factors, as one nonedge in each gives a matching in $\bar G$. Sum their budgets by padding every factor's layout with enclosing boxes for all other factors, also giving any universal vertices enclosing boxes. Use one axis if the result is complete. Conversely all co-bipartite graphs avoid both $P_3+K_1$ and independent sets of size at least three. [Olariu, *Paw-free graphs*](https://www.sciencedirect.com/science/article/abs/pii/0020019088901433).

Write a two-clique graph as $T(B)$ from (5). For $m=1$, any zero entry has fewer than $s$ ones in its row and likewise in its column, since $s$ such neighbours on the opposite clique side would complete $R$. Full lines and bounded degrees give the effective Ferrers bound just proved. For $m=2,s\le1$, the graph excludes a $C_4$ with one additional vertex adjacent to the whole cycle. The column supports of $B$ are laminar, meaning any two are nested or disjoint. Indeed two intersecting incomparable supports give two difference rows and one common row. The difference rows and the two columns give the cycle, and the common row is adjacent to all four vertices. Any finite laminar family consists of intervals in some row order: add singletons and the full row set, and list the leaves of the inclusion tree in depth-first order. Each column interval is the intersection of a prefix and a suffix. These give two Ferrers factors, also allowing empty columns.

For $m\ge3$ or $m=2,s\ge2$, use $T(B)$ for the vertex-by-edge incidence matrix of a triangle-free simple $J$. Three missing matched pairs in a Roberts pattern must cross the clique sides and give a $3$ by $3$ complement identity. Its three columns would be the three edges of a triangle. For two missing pairs, let $x,y$ be the selected rows and $e,f$ the selected columns. A universal extra row must belong to $e\cap f$, of size at most one. A universal extra column must be the edge $xy$, so again there is at most one. If both extra types exist, the common endpoint of $e,f$ is distinct from $x,y$ and $xy$ would close a triangle with $e,f$. Thus two extra vertices cannot occur. All these graphs avoid $R$, while Theorem 5.1 supplies triangle-free roots $J$ with unbounded incidence Ferrers dimension. Equation (5) transfers this dimension exactly to the two-clique graphs. This proves the last row and completes the decision.

The pair classification does not extend by looking for a bounded pair inside a larger list. Forbid $K_3,C_4,P_6$. The whole class is weakly sparse and excludes the eligible forest $P_6$, so Theorem 5.2 supplies a finite budget. Each of its three pairs is unbounded. Omitting $P_6$ permits the high-girth subdivisions, omitting $C_4$ permits all bipartite co-matchings (their induced paths have at most five vertices by the rectangle count), and omitting $K_3$ permits all split graphs. Thus a third forbidden pattern can change the verdict even after every pair has been decided.

## 6. A reduction for binary relational input and the obstruction to forgetting the relations

Consider the following intermediate problem. The input is an explicit finite list of forbidden induced **relational** structures with binary predicates. One designated predicate $E$ is a directed graph. The quantity being bounded is the boxicity of the once-subdivision of its underlying undirected graph. For this problem the yes/no boundedness decision is undecidable. The result concerns the form of a possible reduction to Q43. Its output signature differs from the required ordinary graph signature.

Use emptiness of a conjunctive grammar over the single terminal $a$. A rule $A\to w_1\mathbin{\&}\cdots\mathbin{\&}w_s$ requires the same word to be derivable by each alternative string of grammar symbols $w_i$. The language has the least derivation semantics. Unary emptiness for these finite grammars is undecidable. We can prepend one terminal to the start language with a fresh start rule, so every accepted word has positive length. [Artur Jeż and Alexander Okhotin, *Conjunctive grammars over a unary alphabet: undecidability and unbounded growth*](https://pureportal.spbu.ru/en/publications/conjunctive-grammars-over-a-unary-alphabet%28ba65e7e4-817e-4df2-bb07-9225bb537c5d%29.html)

Add one binary predicate $R_A$ per nonterminal. For each rule require the following universal implication. For each $w_i$, take a chain of variables from $x$ to $y$ with one link per symbol. Use $E$ for a terminal link, $R_B$ for a nonterminal $B$, and $x=y$ for the empty string. Conjoin all chains, using separate internal variables, and conclude $R_A(x,y)$. Universally forbid the start predicate. Enumerating all structures on at most the maximum number of variables in a clause and retaining violations produces the actual finite relational list, including variable identifications.

If $a^k$ is accepted, no directed walk of length $k$ can occur. Induction on a derivation shows that a walk spelling a derived word forces its endpoints into the corresponding predicate: apply each conjunct's factorization to that **same walk**. Thus there are no directed cycles and the longest walk ending at a vertex has length less than $k$. Colour by this length, obtaining a proper $k$-colouring of the underlying graph $J$. Its incidence graph has a budget depending only on $k$. On the old vertices use two orders per colour, putting that colour first in opposite internal orders. For a vertex $w$ not incident with $uv$, one order puts $w$ before both endpoints, since at most one endpoint has its colour. For each order give the old vertices singleton rank intervals and the edge vertices the interval spanned by their two ranks. Every intended incidence survives, and each unwanted incidence is separated. Add one axis of distinct points for the edge vertices with old intervals enclosing them all. This gives at most $2k+1$ axes.

If the language is empty, fix $d$, choose $m$ as in §5 and take the $m$-partite witness there with girth greater than $2m$. Orient from lower part index to higher. A directed path has length at most $m-1$ and there is at most one directed path between given endpoints: two different paths would give an undirected cycle of length at most $2(m-1)$. Include the trivial path for equal endpoints. Interpret $R_A(x,y)$ exactly when such a path exists and $A$ derives the word of its length. This satisfies every implication. Each antecedent chain concatenates to a directed walk. Acyclicity makes it a path, and uniqueness forces all conjuncts to use the same length. The start predicate is empty. The underlying incidence graph needs more than $d$ axes by construction. Thus the two boundedness answers really differ.

**Why the incidence graphs alone cannot carry this reduction.** On the empty-language side the models above can also be built on *every* oriented forest: an acyclic orientation of a forest has unique directed paths. In fact, even on the nonempty side, if the shortest accepted length is at least two, orienting every forest from one bipartition to the other allows all its incidences. All directed paths then have length at most one, and the same exact path interpretation works. We can enforce this length condition by prepending two terminals instead of one.

Consequently on **both** sides the hereditary closure of the uncoloured subdivision outputs includes every induced sample of a subdivided forest. In the nonempty case it nevertheless has bounded boxicity. It cannot have *any* finite uncoloured forbidden induced basis: every alleged finite basis for it would exclude no eligible forest, contradicting the last assertion of Theorem 5.1. This rules out converting this relational reduction by projecting away its auxiliary bits and compiling exactly that projection. A successful transfer must change the output graphs themselves or use a different reduction.

### Compiling the grammar into an ordinary list with a fixed graph interpretation

The input signature can be brought all the way down to ordinary graphs. Precisely, there is a **single fixed graph operation** $T$ for which it is undecidable, given an explicit finite ordinary forbidden induced list $F$, whether $b(T(G))$ is uniformly bounded on the permitted graphs. The construction below specifies the operation as well as the list. All lists in this reduction admit triangle-free graphs of arbitrarily high ordinary boxicity. This locates the remaining discrepancy with Q43 in the observation $T$.

**Three predicates suffice for every grammar.** Number the nonterminals $A_1,\ldots,A_r$, with the fresh prefixed start used above. Put $p=r+2$. Use just three irreflexive directed binary predicates $E,M,D$. A window $X=(x_0,\ldots,x_{p-1})$ is an $E$-walk of $p-1$ steps. Repeated vertices are allowed. On these tuples interpret the terminal link from $X$ to $Y$ as $E(x_{p-1},y_0)$. Interpret nonterminal $A_i(X,Y)$ by
$$
(X=Y\ \land\ A_i\text{ derives }\epsilon)
\quad\lor\quad
\big(M(x_{p-1},y_0)\land D(x_0,y_i)\big).
$$
Nullability is a computable bit for each nonterminal: iterate the grammar rules on the empty word from the empty set of nullable symbols. Substitute these quantifier-free formulas in the universal rule implications of §6, guarding every tuple variable by its window test. Forbid the decoded start on all windows. This gives a computable universal sentence over the fixed signature.

If the grammar accepts $a^h$, any $E$-walk of $p(h+1)-1$ steps splits into $h+1$ consecutive windows with one terminal link between successive windows. The derivation forces the forbidden start. Longest incoming walk length therefore properly colours the underlying graph of $E$ with at most $p(h+1)-1$ colours. The incidence-graph budget from §6 applies.

For the empty-language case use the directed high-girth witnesses of §6. They are acyclic with at most one directed path per ordered pair. Set $M(u,v)$ when there is a positive-length directed path with length congruent to one modulo $p$. Set $D(u,v)$ when there is a directed path of length $np+i$, with $n\ge1$, $1\le i\le r$, and $A_i$ derives $a^n$. The residues for distinct nonterminals are distinct. If the $M$ guard holds, the path from the end of $X$ to the start of $Y$ concatenates with both windows. Its length is $(n-1)p+1$ for some $n\ge1$, so the distance from $x_0$ to $y_0$ is $np$, and the distance to $y_i$ is $np+i$. Uniqueness of directed paths makes the $D$ test exact. Conversely every forward concatenation of windows with distance $np$ between the two starts, in which the first whole window precedes the second, has this guard. Here precedence means that there is a positive directed path from $x_{p-1}$ to $y_0$.

To check a rule, follow each antecedent chain. Equality links have length zero. A terminal link contributes $p$ between starts, and a nonempty nonterminal link contributes $np$ for its derived length $n$. Any nontrivial chain passes through the entire first window before reaching the last. All its constituent paths concatenate in the DAG. Uniqueness forces all conjuncts to give the same total between the common start vertices. If that total is positive, the preceding guard and distance calculation gives the conclusion by the grammar rule. If it is zero, all windows in each chain are identical and the rule yields nullability. The decoded start is empty. Thus the three-predicate models still have unbounded $b(I(\underline E))$ on this outcome.

**One fixed graph operation.** Let $B$ be the cone over the seven-vertex tree whose three arms have lengths one, two and three. Its cone vertex is unique and the three arms have distinct lengths, so $B$ is rigid. Fix an enumeration of its eight vertices and designate six distinct ones as the input and output ports of $E,M,D$. For any uncoloured graph $G$, take as elements the ordered induced embeddings of $B$ in $G$. Between two distinct elements $X,Y$ read each directed predicate by the single adjacency between its output port in $X$ and its input port in $Y$. Make each predicate false on equal elements. This defines three relations on every $G$, even if its copies of $B$ overlap. Define $T(G)$ to be the once-subdivision of the underlying undirected graph of the decoded $E$ relation. Neither $B$ nor $T$ depends on the grammar.

Pull back the universal sentence by replacing each element variable by eight graph variables, checking all required distinctness, edges and nonedges of $B$, and substituting the port tests. The result is universal in the ordinary uncoloured graph language. Let $N$ bound the total graph variables in any one clause after substitution. Enumerate the simple graphs on at most $N$ vertices and output exactly those violating a clause, evaluating all assignments including coincidences. Every violation has such an induced witness. This produces the finite list required by the stated variant.

Every finite irreflexive three-predicate structure embeds in this coding **with exact decoding**. Make a disjoint block $B$ for each element and add only the prescribed output-to-input edges across blocks. A vertex has at most one neighbour in any other particular block, because the six ports are distinct. A triangle cannot use two vertices of a block and one outside. Nor can it use three different blocks, since all interblock edges form a bipartite graph with outputs on one side. Every triangle therefore lies in one block. The triangles of $B$ share its cone vertex and together contain every vertex. Hence any induced embedding of $B$ lies in a single block, where rigidity gives exactly one assignment. The port tests now recover the original structure. Applying this to the witnesses above proves undecidability for the fixed observation $b\circ T$.

**Test against the requested observation.** A triangle-free $G$ has no copy of $B$. Every pulled-back sentence therefore holds on $G$ and $T(G)$ is empty. In particular every list just produced permits the subdivisions of arbitrarily high boxicity in Theorem 5.1, regardless of the grammar. Testing ordinary boxicity on those same lists always yields unboundedness. Even adjoining fixed constraints that preserve every such subdivision as an induced subgraph of some permitted host cannot change this verdict. A transfer to Q43 must control the host graphs on the bounded outcome as well.

### Why selecting only hard encodings on the empty-language branch also fails

Every ordinary bipartite graph occurs induced in an **exact** block encoding on *either* outcome. Orient its edges from left to right, use this as $E$, and take $M,D$ empty. There are no windows since $p\ge3$ and all walks have length at most one. In the block encoding keep just the $E$ output port for each left vertex and the $E$ input port for each right vertex. These vertices induce the given bipartite graph. Consequently even the hereditary closure of the exact encodings of models has unbounded ordinary boxicity on both outcomes.

One might retain only selected high-girth encodings on the empty-language branch and design other hosts for the bounded branch. For the port construction there is a stronger, one-sided obstruction. For a given pair of side types $a,b$ as in Theorem 5.4, call a pattern a *completion of a bipartite forest* if it has a partition into the two prescribed types whose cross edges form a forest. The test is finite, by enumerating partitions, including empty parts.

**Lemma 6.1.** If $F$ contains no completion of a bipartite forest for some choice of side types, the class has unbounded boxicity. Conversely, suppose permitted graphs have induced subgraphs on two homogeneous parts whose cross graphs have girth and average degree simultaneously tending to infinity. Then the list passes this same unboundedness test for at least one choice of types.

For the first assertion take the high-boxicity subdivisions in §5 with girth above the largest forbidden order and complete the two sides to their prescribed types. Every forbidden-size sample has a forest as its cross graph and is thus permitted. If the completions had $h$-axis drawings, the two one-sided extensions per axis of §3 would preserve the cross graph while making both parts cliques. Adding two axes would separate the two parts internally, recovering a subdivision drawing in $2h+2$ axes, a contradiction.

For the converse, pass to one of the three types along a subsequence. Given any fixed forest with a specified bipartition, take a cross graph of girth larger than its order and average degree greater than twice its order. Deleting low-degree vertices gives a nonempty subgraph of minimum degree at least the forest order. Greedy embedding starts each tree root on the required side and embeds all its children with distinct unused neighbours. For a disconnected forest, first join its components into a tree with paths of suitable parity so that both designated sides agree. Use the **order of this larger tree** for both the degree and girth thresholds. The copy of the tree is induced in the cross graph, since a chord would give a cycle of length at most the tree order. Keeping the original vertices gives the desired induced forest (use paths with an internal vertex for every join). Completing the homogeneous parts gives the original pattern exactly. Hence none of these patterns can occur in $F$.

In particular the port encodings of **any sequence** of §6 witnesses with girth and incidence boxicity both tending to infinity satisfy the lemma's converse. Their underlying $E$ graphs have unbounded chromatic number by the $2\chi+1$ incidence bound. Take subgraphs of large minimum degree by criticality. Independently assign each vertex to one of two parts by fair coins. In expectation a quarter of the directed edges go from the first part to the second. For a partition retaining at least that many, keep outputs in the first part and inputs in the second. They are in distinct blocks and induce that bipartite graph, with the required large average degree and girth. The argument uses no other predicate.

Thus even a grammar-dependent strengthening of the finite lists that keeps only such hard port encodings on the unbounded branch cannot yield an undecidability proof for ordinary boxicity. If it did, Lemma 6.1's finite test would recognize every unbounded output and reject every bounded one. This last obstruction makes no assumption about which graphs the other branch retains.

## 7. What is still required

The results above leave the requested predicate unchanged:

$$
\exists d\ge1\;\forall G\;
\bigl(G\in\operatorname{Forb}_{\mathrm{ind}}(F)\Longrightarrow b(G)\le d\bigr).
$$

A negative resolution still needs an effective construction of an actual finite uncoloured list whose class has a uniform finite budget on one source outcome and arbitrarily high boxicity on the other. Sections 1–2 rule out bounded markers and fixed-label repetition. Theorem 5.4 and Lemma 6.1 also rule out reductions whose unbounded branch always has bounded-clique-width witnesses or retains the homogeneous port graphs of the high-girth witnesses, respectively. Theorems 5.7–5.8 similarly decide the existence of bounded-rank, bounded-pair-codegree witnesses and the existence of witnesses of bounded complement rank. Section 3 resolves the finite-list translation for a potential matrix source problem, but does not resolve that source problem.

A positive resolution still needs an algorithm on the remaining inputs. By Theorem 5.5 it suffices to decide whether their permitted prime graphs have bounded boxicity. Both the class and its complement can then contain arbitrarily large ordinary bicliques. For classes excluding an induced matching of some size, §5 reduces the unresolved decision to the split and two-clique matrix inputs. Section 3.4 also reduces the whole matrix problem to finite graph inputs forcing two cliques. Theorem 5.9 settles all lists of length at most two, so an undecidability proof cannot always output only two graphs. The finite matrix decision remains unresolved when all identity matrices are permitted, a complement identity is excluded, both constant squares are unbounded, and entire star forests in at least one specified orientation are permitted. These are necessary conditions for the matrix cases still outside the tests, without an assertion of unboundedness on their conjunction.

Nor does the quantifier form alone imply computable budget extraction from a hypothetical boundedness decider. For comparison, let $f(e,n)$ equal the halting time of program $e$ if it halts within $n$ steps, and zero otherwise. This is computable, and $\sup_n f(e,n)$ is finite for every $e$. A computable upper bound on all these finite suprema would decide halting by running $e$ for that many steps. This is a general computability example, not a reduction to boxicity. An implication for the graph problem needs an additional graph-specific argument.

**Outstanding issues:** the boundedness decision for arbitrary finite forbidden induced lists; and safe budget extraction on all bounded inputs. Neither is marked resolved.

## References

**[Q43]** [Supplied repository analysis, commit b5758a8](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5758a8/docs/research/responses/pending/Q43-analysis.md), especially §9. This is the baseline supplied with the request, not a new result of the present document.

**[E]** Louis Esperet, [*Boxicity of graphs with bounded degree*](https://oc.g-scop.grenoble-inp.fr/esperet/publications/boxicity.pdf), Theorem 1. The stated $\Delta^2+2$ bound follows from its bound $2\lfloor\Delta^2/2\rfloor+2$.

**[CFM]** L. Sunil Chandran, Mathew C. Francis and Rogers Mathew, [*Chordal Bipartite Graphs with High Boxicity*](https://arxiv.org/pdf/0906.0541), arXiv:0906.0541v2, 2009. Theorem 1; §4 and Figure 1; Lemmas 9–10. The $P_9$-free argument in §4.2 above is proved here and is not attributed to this source. No novelty claim is made for that argument.

**[FH]** Stéphane Földes and Peter L. Hammer, [*Split Graphs Having Dilworth Number Two*](https://doi.org/10.4153/CJM-1977-069-1), Canadian Journal of Mathematics 29(3), 1977, pp. 666–672, Theorem 1.
