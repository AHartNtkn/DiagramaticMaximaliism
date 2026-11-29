# Q47-request-01 · Effective assembly synthesis and tests for unbounded width

## Status

**This does not fully resolve Q47.** The remaining obligation is a total decision procedure for bounded clique-width of classes specified by arbitrary finite lists of forbidden induced subgraphs, or an undecidability reduction producing such lists. Neither is established here.

Section 6 gives terminating tests for several families of unbounded-width witnesses, including all powers of cycles. Section 6.13 reduces the outstanding decision to monadically dependent classes that exclude an explicit square grid as an induced minor after adjacency is toggled between any fixed number of vertex groups. Section 6.11 gives an unconditional reduction on actual finite lists that eliminates modules of any prescribed small sizes from their forbidden graphs. Section 6.12 decides boundedness for permitted finite samples on a fixed cycle of ordered parts with arbitrary increasing comparison maps. Section 6.14 gives necessary and sufficient tests for a finite forbidden permutation-pattern problem to transfer exactly to a finite ordinary graph list through inversion graphs. Section 6.15 rules out a fixed substitution-template bound on the irredundant forbidden graphs in an undecidability reduction. Section 6.16 decides the coloured bipartite source problem of Section 6.7 through pattern order three, with no bound on the input palette. Section 6.17 gives computable lower bounds on the number of negative tests required as the template size grows. Section 6.18 decides when the full substitution closure yields a finite prime forbidden list of the same width-boundedness verdict. Section 6.19 gives the corresponding test for disjoint union and complete join jointly and applies it to every coloured bipartite input. For arbitrary input the positive synthesis result is as follows.

> Given a finite forbidden list, there is an algorithm that terminates exactly when the permitted class has bounded clique-width. Whenever it terminates, it returns a sufficient label budget, an exact finite tree grammar, and a terminating parser for every permitted finite graph.

In particular, the proposed possibility that existence is decidable but a sufficient budget cannot be extracted is ruled out. The proof uses a decidable test for each proposed **rank-width** bound. It does not assert a decision procedure for each exact clique-width bound.

All deductions below are proved from the stated definitions and the cited theorems. The literature checks did not identify an applicable total recognition theorem or a finite-forbidden-list undecidability reduction. That search result is not a proof of undecidability, nor a proof that no resolution exists in the literature.

## 1. Precise decision problem

All graphs are finite, simple, and undirected. Write

\[
\mathcal C_F=\{G: \text{no }H\in F\text{ is isomorphic to an induced subgraph of }G\}.
\]

The empty graph is an induced subgraph of every graph, including itself. Label budgets are positive integers; choose clique-width zero for the empty graph, which does not affect any boundedness statement.

Define

\[
B(F)\iff \exists k\ge1\ \forall G\in\mathcal C_F\quad
\operatorname{cw}(G)\le k.
\]

### Proposition 1

An assembly grammar satisfying the request exists if and only if \(B(F)\) holds.

**Proof.** Every term over the prescribed \(k\)-label operations evaluates to a graph of clique-width at most \(k\). Coverage therefore implies \(B(F)\). Conversely, if \(k\) bounds the class, the finite automaton constructed in Section 4 accepts exactly the \(k\)-expressions evaluating to members of \(\mathcal C_F\), and every graph in that class has such an expression. The parser in Section 4 terminates by this coverage. ∎

The nontrivial effective question is whether one can decide \(B(F)\) from \(F\), with termination on every input.

## 2. A proposed rank-width bound is decidable

For \(r\ge1\), define

\[
R(F,r)\iff
\forall G\in\mathcal C_F\quad\operatorname{rw}(G)\le r.
\]

### Theorem 2

There is a terminating algorithm, uniform in \(F\) and \(r\), deciding \(R(F,r)\). If the answer is false, it also returns a permitted graph \(H\), with an explicit expression using at most \(2^{r+2}-1\) labels, such that \(\operatorname{rw}(H)>r\).

### 2.1 The imported results and their effectivity

The proof uses three results.

1. **Width comparison.** For every graph \(G\),
   \[
   \operatorname{rw}(G)\le\operatorname{cw}(G)
   \le2^{\operatorname{rw}(G)+1}-1.
   \]
   This is Oum–Seymour, Proposition 6.3 [OS].

2. **An explicit obstruction bound.** Every excluded vertex-minor for rank-width at most \(r\), with \(r\ge1\), has at most
   \[
   N_r=\frac{6^{r+1}-1}{5}
   \]
   vertices. Rank-width does not increase under vertex-minors. These are results of Oum; the size bound is Theorem 5.4 [O].

3. **Effective logic and automata.** For a given finite graph \(J\), one can construct a \(C_2\mathrm{MSO}_1\) sentence asserting that \(J\) is isomorphic to a vertex-minor. Given a label budget and a counting monadic second-order sentence, one can construct a finite tree automaton for expressions whose evaluated graphs satisfy the sentence. See Courcelle–Oum, Theorem 6.5(2) and the automaton construction in the proof of Lemma 6.9 [CO].

Here \(C_2\mathrm{MSO}_1\) permits quantification over vertices and sets of vertices, together with the predicate that a vertex set has even cardinality. A vertex-minor is obtained by vertex deletions and local complementations; local complementation at \(v\) toggles adjacency between each two distinct neighbours of \(v\).

The following argument derives Theorem 2 from these results; it is not a claim that one of the cited papers directly states Theorem 2.

### 2.2 A counterexample of bounded width suffices

We first prove the one-vertex extension inequality

\[
\operatorname{rw}(G)\le\operatorname{rw}(G-v)+1.\tag{1}
\]

For a subset \(X\subseteq V(G)\), its cut rank is the rank over \(\mathbb F_2\) of the adjacency matrix with rows indexed by \(X\) and columns indexed by \(V(G)\setminus X\). A rank-decomposition is a subcubic tree whose leaves are bijectively indexed by the vertices. Each tree edge partitions the leaves and thus defines a cut rank; the width is the maximum cut rank. Rank-width is the minimum width over these trees. For graphs of order at most one, it is zero [OS, Section 6].

Take a rank-decomposition of \(G-v\), subdivide one tree edge, and attach a leaf indexed by \(v\) at the new subdivision vertex. For an old cut, the new adjacency matrix has at most one additional row or column, so its rank rises by at most one. Each cut replacing the subdivided edge has the same property. The new cut separating \(v\) has rank at most one. Graphs of order at most two can be checked directly. This proves (1).

Suppose \(R(F,r)\) is false. Choose \(H\in\mathcal C_F\) with \(\operatorname{rw}(H)>r\) and minimum vertex count. The class \(\mathcal C_F\) is closed under deleting vertices, so

\[
\operatorname{rw}(H-v)\le r
\qquad(v\in V(H)).
\]

By (1),

\[
r<\operatorname{rw}(H)\le r+1.
\]

Consequently [OS],

\[
\operatorname{cw}(H)\le K_r:=2^{r+2}-1.
\]

We have proved the equivalence

\[
\neg R(F,r)
\iff
\exists H\left[
H\in\mathcal C_F\ \land\
\operatorname{rw}(H)>r\ \land\
\operatorname{cw}(H)\le K_r
\right].\tag{2}
\]

The reverse implication is immediate. Heredity is essential to the forward implication.

### 2.3 Constructing the sentence uniformly

For each finite graph \(J\), let \(\operatorname{Ind}_J\) be the first-order sentence saying that some distinct vertices induce \(J\): use one variable per vertex of \(J\), assert pairwise distinctness, assert adjacency for every edge of \(J\), and assert nonadjacency for every distinct nonedge. For the empty graph, this sentence is true.

Construct

\[
\varphi_F=\bigwedge_{J\in F}\neg\operatorname{Ind}_J.
\]

An empty conjunction is true. Thus \(G\models\varphi_F\) exactly when \(G\in\mathcal C_F\).

Next enumerate all graphs on at most \(N_r\) vertices and retain precisely those of rank-width greater than \(r\). Call this finite list \(\mathcal O_r\). This step is effective: for each finite graph, enumerate the finitely many leaf-indexed cubic trees after suppressing degree-two vertices, compute their cut ranks by binary Gaussian elimination, and minimize their widths. Small orders are handled by the convention above.

There is no need to determine which members of \(\mathcal O_r\) are minimal obstructions. Oum's theorem and vertex-minor monotonicity give

\[
\operatorname{rw}(G)>r
\iff
\exists J\in\mathcal O_r\quad J\le_{\mathrm{vm}}G.\tag{3}
\]

For the forward direction, choose a vertex-minor \(J\) of \(G\) of minimum vertex count subject to \(\operatorname{rw}(J)>r\). Every vertex-minor of \(J\) with fewer vertices has rank-width at most \(r\), so \(J\) is an excluded vertex-minor in the sense of [O] and has the required size. For the reverse direction, use monotonicity. This minimum is taken by vertex count; local complementation alone can change the isomorphism type without changing the vertex count.

Let \(\operatorname{VM}_J\) be the sentence from [CO, Theorem 6.5(2)]. Its construction is uniform in \(J\): write the first-order sentence specifying \(J\) up to isomorphism and translate it backwards through the fixed vertex-minor transduction of Theorem 6.5(1).

The effectively constructed sentence

\[
\theta_{F,r}
=\varphi_F\land
\bigvee_{J\in\mathcal O_r}\operatorname{VM}_J
\]

therefore defines exactly the \(F\)-free graphs of rank-width greater than \(r\).

### 2.4 The terminating test

Compile \(\theta_{F,r}\) to a finite tree automaton over \(K_r\)-expressions, using [CO]. Test whether its language is empty.

- If the language is empty, (2) proves \(R(F,r)\).
- If it is nonempty, extract an accepted term and evaluate it. Its graph is a witness to \(\neg R(F,r)\).

For completeness, tree-automaton emptiness is a finite reachability computation. Initially mark the states attainable at nullary symbols. Repeatedly mark a transition's output when every input state has been marked. Stop when no additional state is marked. The language is nonempty exactly when an accepting state is marked. Store a witnessing term when a state is first marked to obtain an accepted term in the nonempty case.

All enumerations and computations in this test are finite. The bound \(N_r\) establishes uniform effectivity; a non-effective appeal to the existence of finite obstruction sets would not suffice. This proves Theorem 2. ∎

**Caution.** Testing only whether a graph in \(\mathcal O_r\) is itself \(F\)-free would be incorrect. The class \(\mathcal C_F\) need not be closed under local complementation. The proof instead uses an induced-minimal counterexample to obtain the width budget, and then tests the full sentence over expressions of that budget.

## 3. What this settles about recognition and extraction

### 3.1 A synthesis procedure terminating on every positive instance

Given \(F\), run the test for \(R(F,r)\) at \(r=1,2,3,\ldots\). At the first true result, return

\[
k=2^{r+1}-1
\]

and the automaton and parser of Section 4.

If \(B(F)\) holds with some clique-width bound \(c\), then rank-width is at most \(c\) [OS], so the search terminates no later than the test at \(r=\max(1,c)\). Conversely, any terminating run has proved a rank-width bound, which gives the returned clique-width bound [OS].

Thus the procedure terminates **exactly** on the positive instances of Q47. In computability terminology, \(B\) is computably enumerable, giving the upper bound

\[
B\in\Sigma^0_1.
\]

This does not assert \(\Sigma^0_1\)-completeness or undecidability. Merely writing \(B(F)\) as an existential width quantifier followed by a universal graph quantifier would give a weaker upper bound and would miss Theorem 2.

The two relevant budgets differ:

| Use | Label budget |
|---|---:|
| Search for a counterexample to rank-width at most \(r\) | \(2^{r+2}-1\) |
| Output after proving rank-width at most \(r\) | \(2^{r+1}-1\) |

### 3.2 Recognition cannot be decidable while sufficient-budget extraction is impossible

Suppose a total decider for \(B\) is available. On a positive answer, run the preceding search. Its termination is guaranteed, and it produces all the positive outputs required in the request.

On a negative answer, for each requested budget \(k\), use Theorem 2 with \(r=k\). Since unbounded clique-width is equivalent to unbounded rank-width [OS], the test produces a permitted graph \(G_k\) satisfying

\[
\operatorname{cw}(G_k)\ge\operatorname{rw}(G_k)>k.
\]

This gives a terminating witness procedure for every budget, with its totality justified by the negative answer and the decider's correctness theorem. Conversely, a total solver meeting Q47's endpoint decides \(B\). Therefore the total endpoint and boundedness recognition have the same decidability status.

If “recognizable” means only that positive instances can be detected by a procedure permitted to run forever otherwise, that weaker property is already proved, together with budget extraction. Under either reading, no separate inability to extract a sufficient budget remains.

### 3.3 A stream of counterexamples does not decide the negative case

The positive search can output the graph returned by every false test before proceeding to the next \(r\). On an unbounded class, it produces graphs of increasing lower bounds on clique-width indefinitely. On a bounded class, it eventually stops and returns a grammar.

This is a uniform, productive procedure, but it does not return a finite negative answer on an unbounded class. The procedure gives no rule for concluding from a finite initial segment that all future tests will fail. Particular forbidden lists can still have independent finite proofs of unboundedness, as Section 5.2 demonstrates.

Because the positive instances are computably enumerable, a semidecision procedure for all negative instances would suffice to decide the problem: run the two searches in parallel and return the first answer. No such negative semidecision procedure is supplied here.

### 3.4 An equivalent formulation using total computable bounds

The following statements are equivalent:

1. \(B\) is decidable.
2. There is a total computable function \(h(F)\ge1\) such that whenever \(B(F)\) is true, every graph in \(\mathcal C_F\) has clique-width at most \(h(F)\).
3. There is a total computable function \(b(m)\ge1\) bounding the clique-width of every bounded class whose forbidden graphs all have at most \(m\) vertices.

**Proof.** For 1 ⇒ 2, use the positive synthesis procedure after a positive decision, and return 1 after a negative decision. For 2 ⇒ 1, decide \(R(F,h(F))\). If \(B(F)\) is true, the guarantee for \(h\) and \(\operatorname{rw}\le\operatorname{cw}\) make this test true. If this test is true, the rank-width/clique-width inequality implies \(B(F)\).

For 1 ⇒ 3, enumerate all subsets of the finite set of isomorphism types of graphs of order at most \(m\), including order zero. Decide \(B\) for each subset, compute a sufficient bound for each positive subset, and take their maximum together with 1. These subsets include an isomorphic version of every forbidden list in question; duplicate entries in a list have no effect. Finally, 3 ⇒ 2 follows by taking \(m=\max(\{1\}\cup\{|V(H)|:H\in F\})\). ∎

A finite maximum in statement 3 exists for each fixed \(m\), simply because there are finitely many lists up to redundancy and isomorphism. That existence argument does not establish that the maxima are bounded by a computable function of \(m\). This is another precise form of the unresolved total-recognition obligation.

## 4. Exact grammar and parser once a budget is obtained

This section completes the synthesis outputs and verifies the edge cases already identified in the request.

Fix \(k\ge1\), and let

\[
m=\max\bigl(\{1\}\cup\{|V(H)|:H\in F\}\bigr).
\]

Let \(T_{k,m}\) be the finite set of label-preserving isomorphism classes of graphs on at most \(m\) vertices, with labels in \([k]\). It includes the empty graph type \(\epsilon\). For a labelled graph \(G\), define

\[
\tau(G)=\{[G[U]]:\ U\subseteq V(G),\ |U|\le m\}.
\]

An automaton state is a subset of \(T_{k,m}\). A crude finite bound is

\[
|T_{k,m}|\le\sum_{s=0}^{m}k^s2^{\binom{s}{2}},
\qquad
|Q|\le2^{|T_{k,m}|}.
\]

Enumerate labelled adjacency matrices and quotient by label-preserving isomorphism to construct these states explicitly. The transitions are:

| Operation | Output state |
|---|---|
| Empty graph | \(\{\epsilon\}\) |
| One vertex with label \(i\) | \(\{\epsilon,[v_i]\}\) |
| Disjoint union, states \(S,T\) | \(\{[A\oplus B]:[A]\in S,[B]\in T,\ |V(A)|+|V(B)|\le m\}\) |
| Relabel \(i\to j\), state \(S\) | \(\{[\rho_{i\to j}(A)]:[A]\in S\}\) |
| Add edges between labels \(i\ne j\), state \(S\) | \(\{[\eta_{i,j}(A)]:[A]\in S\}\) |

In the union transition, choose disjoint vertex sets for \(A\) and \(B\) before taking their disjoint union. Different choices give the same labelled isomorphism class.

**Invariant.** The state at every term node is \(\tau(G)\), where \(G\) is that node's evaluated labelled graph.

The nullary cases are immediate. A subset of vertices of a disjoint union is uniquely the union of its subsets from the two child graphs. Conversely, any two such subsets can be selected simultaneously because the child vertex sets are disjoint. Relabelling and adding all edges between two labels commute with restriction to an induced vertex set. These facts prove the invariant by induction on the term.

A state is accepting precisely when none of its types becomes isomorphic to a graph in \(F\) after forgetting labels. Therefore

\[
t\text{ is accepted}
\iff
\operatorname{val}(t)\in\mathcal C_F.
\]

This establishes soundness for any \(k\); the width bound obtained in Section 3 establishes coverage.

### Parsing and drawing

Given a finite input graph \(G\), first decide whether \(G\in\mathcal C_F\) by enumerating injections from each forbidden graph's vertex set to \(V(G)\) and testing all adjacencies and nonadjacencies. If the test fails, return a forbidden induced subgraph witness.

Otherwise enumerate the finite operation trees in increasing size, retaining accepted trees. Evaluate each retained tree and test whether its unlabelled graph is isomorphic to \(G\), by enumerating vertex bijections when the vertex counts match. Return the first matching tree together with a matching bijection. Under the established width bound this terminates.

The returned syntax tree is itself the assembly diagram. Each creation leaf corresponds to one output vertex; no operation identifies two vertices. A concrete layout is obtained by giving the leaves consecutive horizontal coordinates, assigning each internal node the average coordinate of its descendant leaves, and using depth as its vertical coordinate. Label each node with its operation and draw parent–child segments.

The evaluated graph can also be drawn with finite rational data. Enumerate its vertices as \(v_1,\ldots,v_n\), place \(v_j\) at

\[
\left(\frac{2j}{1+j^2},\frac{1-j^2}{1+j^2}\right),
\]

and draw exactly the evaluated edges as straight segments. These points are distinct and lie on the unit circle. Crossings do not create vertices. For \(n=0\), draw no vertices or segments. The matching bijection identifies this drawing's vertices with those of the supplied graph. No claim of planarity or geometric intersection semantics is needed for this assembly drawing.

### Empty specifications and empty graphs

- If \(F\) includes the empty graph, \(\mathcal C_F\) is empty. Budget 1 and an automaton with no accepting states solve the positive synthesis task vacuously. The type construction also rejects every expression because \(\epsilon\) belongs to every reachable state.
- If \(F\) is empty, every graph is permitted. The subcubic family in Section 5.2 proves that no uniform budget exists.
- If \(F=\{K_1\}\), only the empty graph is permitted; the grammar consisting of the empty term suffices.

## 5. The separating controls, with explicit witnesses

### 5.1 Two labels can coexist with arbitrarily many interval axes

For \(F=\{P_4\}\), the permitted graphs are the cographs, generated by disjoint union and complete join [DJP, Section 2]. An explicit regular tree grammar, written with finite right-hand-side trees, is

\[
S\to\epsilon\mid v_1\mid S\oplus S\mid
\rho_{2\to1}\!\left(
\eta_{1,2}\bigl(S\oplus\rho_{1\to2}(S)\bigr)
\right).
\]

Every expansion ends with all vertices labelled 1. The last production assigns label 2 to the vertices of its second child, joins the two label classes, and restores label 1. Thus it evaluates to complete join. The production trees are finite, so introducing auxiliary states for their proper subtrees converts them to an ordinary finite bottom-up tree automaton. Soundness and coverage follow from the cograph characterization [DJP].

For \(n\ge1\), define

\[
C_n=K_{2n}-\{a_ib_i:1\le i\le n\}.
\]

This is the complete join of \(n\) edgeless two-vertex graphs and hence has clique-width at most 2. Its boxicity is exactly \(n\), as the following direct argument shows.

Suppose vertices are assigned products of intervals, with intersection equivalent to graph adjacency. In a given coordinate, suppose the intervals for \(a_i\) and \(b_i\) are disjoint. For every \(j\ne i\), each interval for \(a_j\) or \(b_j\) must intersect both of those disjoint intervals, because the corresponding cross pairs are edges. Both intervals therefore span the gap and intersect each other. This coordinate can separate at most one of the missing pairs. The \(n\) missing pairs consequently require at least \(n\) coordinates.

For an explicit construction in \(n\) coordinates, in coordinate \(i\) assign \([0,1]\) to \(a_i\), \([2,3]\) to \(b_i\), and \([0,3]\) to every other vertex. The products of these intervals have exactly the required intersections. Thus \(\operatorname{box}(C_n)=n\).

### 5.2 Three interval axes can coexist with unbounded assembly width

Define the actual finite forbidden list

\[
F_3=\{K_1\vee H:\ H\text{ has vertex set }\{1,2,3,4\}\}.
\]

Here \(\vee\) adds every edge between the two disjoint vertex sets. An explicit finite enumeration of this list is: enumerate the 64 subsets of

\[
\{12,13,14,23,24,34\},
\]

and for each subset use that edge set on vertices 1–4, add vertex 0, and add edges \(01,02,03,04\). Duplicate isomorphism types can be retained.

A graph with a vertex of degree at least four induces a member of this list on that vertex and four neighbours. Conversely, a graph inducing any member of the list has a vertex of degree at least four. Therefore

\[
\mathcal C_{F_3}=\{G:\Delta(G)\le3\}.
\]

Adiga–Chandran prove that every graph of maximum degree at most three has boxicity at most three, with a linear-time construction [AC].

For an explicit sequence of permitted graphs, let

\[
V(W_n)=\{(i,j,d):1\le i,j\le n,\ d\in\{N,E,S,W\}\}.
\]

Add the four cycle edges \(NE,ES,SW,WN\) for each fixed pair \((i,j)\). Also add

\[
(i,j,E)(i,j+1,W)\quad(j<n),
\qquad
(i,j,S)(i+1,j,N)\quad(i<n).
\]

Every vertex has two cycle neighbours and at most one additional neighbour, so \(W_n\in\mathcal C_{F_3}\). Contracting each four-cycle yields the \(n\times n\) grid \(Q_n\).

We give the necessary treewidth lower bound explicitly. In \(Q_n\), the connected vertex sets \(R_i\cup C_j\), formed from row \(i\) and column \(j\), pairwise intersect. Any vertex set of size less than \(n\) misses a row and a column and therefore misses one of these unions. In a tree decomposition, the bag indices meeting any connected vertex set form a subtree. These subtrees pairwise intersect, so the Helly property for subtrees of a tree gives a bag meeting every union. That bag has at least \(n\) vertices. Thus \(\operatorname{tw}(Q_n)\ge n-1\).

For the Helly property used here, root the indexing tree and choose a subtree whose root-most vertex has greatest depth. Pairwise intersection implies that this vertex belongs to every other subtree: the two root-most vertices lie on the path from the root to any intersection vertex, and the chosen one lies between the other root-most vertex and that intersection vertex.

Treewidth cannot increase under the contractions above: in a tree decomposition replace both endpoints of each contracted edge by the new vertex; their sets of bag indices intersect at a bag for that edge, so the new vertex's bag indices remain connected. Hence

\[
\operatorname{tw}(W_n)\ge\operatorname{tw}(Q_n)\ge n-1.
\]

Gurski–Wanke prove that a graph with no \(K_{t,t}\) subgraph satisfies

\[
\operatorname{tw}(G)\le3\operatorname{cw}(G)(t-1)-1
\qquad(t>1).
\]

See [GW]. Since \(\Delta(W_n)\le3\), it has no \(K_{4,4}\) subgraph. Consequently

\[
n-1\le9\operatorname{cw}(W_n)-1,
\qquad
\operatorname{cw}(W_n)\ge n/9.
\]

For each budget \(k\ge1\), the graph \(W_{9k+1}\) is therefore an explicitly specified permitted graph with clique-width greater than \(k\). This proves the required quantified failure statement for the particular finite list \(F_3\).

## 6. Partial decisions for unbounded width

### Scope of related results

The following distinctions matter to the unresolved obligation.

**A fixed graph is not a graph class.** An algorithm computing or approximating the clique-width of one finite graph does not decide whether a finite forbidden list admits graphs of arbitrarily large width. Theorem 2 supplies more than individual recognition, but only for a specified rank-width threshold.

**Restricted forbidden-list classifications are not arbitrary-list recognition.** The survey cited in the request is correctly titled *Clique-Width for Hereditary Graph Classes*, by Dąbrowski, Johnson, and Paulusma [DJP]. Its classifications do not supply the requested uniform algorithm. A list of unresolved special cases in an older survey is also not, by itself, evidence that the uniform decision problem has been proved undecidable or remains open today.

**A supplied tree interpretation already gives the missing kind of presentation.** Dumas–Lopez's 2026 decision result for labelled well-quasi-ordering takes an MSO interpretation from finite trees as input [DL, Theorem 4]. It does not construct such an interpretation from arbitrary \(F\). Their concluding section explicitly identifies the bounded-clique-width assumption as a limitation.

**What happens to width in the joint embedding reduction.** Braunfeld proves undecidability of the joint embedding property from finite forbidden induced-subgraph lists [B, Theorem 1.2]. In fact every output of that construction has unbounded clique-width. The canonical structure $A^*$ from [B, §§3.3 and 3.6] contains coordinate vertices $p_i$ and, for each ordered pair $(i,j)$, a vertex $g_{i,j}$ connected to $p_i$ and $p_j$ by two length-two projection paths with separate coding vertices. Given any finite simple graph $J$, assign its vertices distinct coordinate indices. For each edge with indices $i<j$ retain $g_{i,j}$ and the two projection coding vertices. Retain the chosen coordinates. The induced graph is precisely $J$ with each edge replaced by a path of length four: the successor relation uses other coding vertices, and the model has no other edges on the chosen set. These finite pieces of $A^*$ are required for *every* tile set. The ordinary graph encoding in [B, Definition 4.4 and Theorem 4.17] retains the original graph induced on the wheel basepoints.

Taking $J=W_n$ from Section 5.2 gives permitted subcubic graphs of treewidth at least $n-1$ and clique-width at least $n/9$ on both outcomes of the tiling problem. This persists for any hereditary strengthening that still admits all the finite canonical coordinate diagrams. Thus restricting the choices of tiles or changing the wheel markers, while retaining those diagrams as induced graphs, cannot yield a bounded branch. [Braunfeld, *The undecidability of joint embedding and joint homomorphism for hereditary graph classes*](https://dmtcs.episciences.org/articles/5923/download)

**Arbitrarily large permitted graphs do not imply unbounded width.** If no forbidden graph is complete, all complete graphs survive; if no forbidden graph is edgeless, all edgeless graphs survive. Conversely, forbidding a clique \(K_s\) and an edgeless graph on \(t\) vertices bounds graph order by the finite Ramsey theorem. The latter finiteness can be proved by the recurrence \(R(s,t)\le R(s-1,t)+R(s,t-1)\), with \(R(1,t)=R(s,1)=1\): partition a vertex's remaining vertices into neighbours and nonneighbours and apply induction. Thus even infinitude of a finite-forbidden class has a direct decision test; a computation encoding must specifically control width. Handle an empty forbidden graph first, since it makes the class empty.

### 6.1 Deciding whether sparse graphs witness unbounded width

Call a forest a *tripod forest* if each component has at most three leaves. Let
$\mathcal S$ consist of these forests and $\mathcal T$ of their line graphs.
Both families are hereditary. In a line graph, restricting to selected vertices
amounts to retaining the corresponding edges of the original forest.

**Proposition 3.** For an arbitrary finite $F$, the following are equivalent.

1. For some $t\ge2$, the graphs in $\mathcal C_F$ with no $K_{t,t}$ subgraph have unbounded clique-width.
2. $F\cap\mathcal S=\varnothing$ or $F\cap\mathcal T=\varnothing$.
3. The graphs in $\mathcal C_F$ with maximum degree at most four have unbounded clique-width.

**Proof.** Fix $t\ge2$ and add to $F$ every graph on $2t$ vertices that contains a spanning $K_{t,t}$ as a subgraph. Call the resulting list $F_t$. Its class is exactly the slice in (1) for this $t$. It forbids both a clique and a complete bipartite graph. On this slice bounded clique-width implies bounded treewidth by [GW]. Bounded treewidth implies bounded clique-width by the standard width comparison. Lozin and Razgon's Theorem 4 therefore makes boundedness equivalent to $F_t$ containing both a tripod forest and the line graph of a tripod forest. In particular, if $F$ already contains both, (1) fails for every $t$. [Lozin and Razgon, *Tree-width dichotomy*](https://wrap.warwick.ac.uk/id/eprint/163199/1/WRAP-Tree-width-dichotomy-2022.pdf) · [Corneil and Rotics, *On the relationship between clique-width and treewidth*](https://doi.org/10.1137/S0097539701385351)

For (2) implies (3), instead add the finite list $D$ of graphs on six vertices with a universal vertex. This restricts the class to maximum degree four. Every member of $\mathcal S$ has maximum degree at most three, and every member of $\mathcal T$ has maximum degree at most four since each endpoint of an edge has at most two other incident edges. Thus $D$ contributes no member of either family. If (2) holds, Lozin and Razgon give unbounded treewidth for $\mathcal C_{F\cup D}$. Its degree bound excludes $K_{5,5}$, so [GW] gives unbounded clique-width. This also proves (3) implies (1) with $t=5$. ∎

The criterion is effective directly on $F$. For a candidate line graph on $h$ vertices one need only enumerate forests with $h$ edges and no isolated vertices. Their order is at most $2h$. The empty root forest covers $h=0$. When (2) holds, Theorem 2 applied to $F\cup D$ at $r=k$ returns a degree-at-most-four counterexample to budget $k$.

One can also recognize exactly when the *entire* class excludes some $K_{t,t}$ as a subgraph. Test whether $F$ contains a clique and a graph induced in a complete bipartite graph, allowing one part of size zero. Necessity follows by testing large cliques and large balanced complete bipartite graphs. For sufficiency, a forbidden clique $K_p$ rules out a clique of size $p$ on either side of a biclique. If the second forbidden graph embeds in $K_{s,s}$, Ramsey's theorem gives independent $s$-sets on both sides of every $K_{R(p,s),R(p,s)}$ subgraph of a $K_p$-free graph. They induce $K_{s,s}$, a contradiction. The empty forbidden graph is immediate. On every input passing this recognition test, Proposition 3 decides Q47 with both outcomes. Complementing every graph in $F$ gives a second such test since the cut matrices of a graph and its complement differ by an all-ones matrix, of rank at most one. The same rank-decomposition bounds their rank-widths within one of each other. Positive outputs for the original $F$ then come from Section 3.

### 6.2 Recognizing infinite families of dense witnesses

There is a separate decision test for forbidden lists admitting a Brignall–Cocks array. The following version allows the relation between distant columns to be given by a monadic second-order formula on a word. In particular it searches all four-letter arrays with empty bond relation in one finite computation.

Use columns $i\in\mathbb N$ and rows $a\in\mathbb N$. A word on a finite alphabet supplies a link type $\alpha_i\in\{0,1,2,3\}$ and a bit $\gamma_i$ at each column. Within column $i$ every pair of distinct vertices is adjacent if $\gamma_i=1$, and none is adjacent otherwise. Between $(i,a)$ and $(i+1,b)$ the four link types test respectively $a=b$, $a\ne b$, $a\ge b$ and $a<b$. Between nonconsecutive columns adjacency depends only on the bond predicate $\beta(i,j)$. Write $\mathcal G^\delta$ for all finite induced subgraphs of this array, with $\delta=(\alpha,\beta,\gamma)$. Brignall and Cocks characterize unbounded clique-width of $\mathcal G^\delta$ by the number of distinct first-row neighbourhoods in the second row on finite initial intervals of columns. [Brignall and Cocks, *A framework for minimal hereditary classes of graphs of unbounded clique-width*, §§2–3 and Theorem 3.16 in the author manuscript](https://www.rbrignall.org.uk/papers/cw-framework.pdf)

**Proposition 4.** Given $F$, a finite column alphabet with the two letter maps above, and an MSO formula for the bonds on the ordered column word, one can decide whether **some** infinite word defines an unbounded-width $\mathcal G^\delta\subseteq\mathcal C_F$. On success one can return an ultimately periodic word and, for each budget, a finite permitted graph exceeding it. The bond formula is evaluated on the smaller and larger column in that order, so the resulting adjacency is symmetric.

**Proof.** For a forbidden graph $H$ on $h$ vertices, enumerate all weak orders of the $h$ row indices, including ties. For each weak order, existentially quantify $h$ column positions in the word. Require distinct columns for vertices tied in row. Test each pair for the edge or nonedge prescribed by $H$. Equality of columns, succession of columns and the bond formula are word predicates. Every comparison of rows needed at that pair has already been fixed by the weak order. The disjunction expresses an induced copy of $H$. Indeed the row order of any actual copy occurs in the disjunction, and each guessed weak order can be realized by consecutive row numbers starting with 1. The empty graph gives the true sentence. Negating these occurrence formulas and taking their conjunction expresses $\mathcal G^\delta\subseteq\mathcal C_F$.

Let $A(x,z)$ be adjacency from row 1 in column $x$ to row 2 in column $z$. This too is a word formula. Require an infinite set $X$ of columns satisfying
\[
 \forall x,y\in X\quad x\ne y\ \Longrightarrow\
 \exists z\ \big(A(x,z)\mathbin{\mathrm{xor}} A(y,z)\big).
\]
Infinitude of $X$ says that it contains a position above every given position. For any $d$ members of such a set, one initial interval contains those $d$ columns and a distinguishing column for each pair. The two-row parameter on this interval is at least $d$. Conversely, if there were only finitely many distinct infinite neighbourhoods, restricting them to any initial interval would give at most that many. With infinitely many neighbourhoods choose the least representative of each. Thus the sentence expresses exactly the unboundedness condition of the cited theorem.

Conjoin both conditions and compile to a Büchi word automaton. Nonemptiness is equivalent to a reachable accepting state on a nonempty directed cycle. Reading a path to that state and then repeating the cycle produces the required word. On this word, every entry of a finite rectangle is computable by evaluating the bond formula with two marked positions, again by the word-automaton construction. Enumerate square prefixes and compute their rank-width as in Section 2. Every finite induced subgraph of the array lies in some square prefix. By monotonicity and the width inequalities some prefix has rank-width greater than any specified $k$. Return that ordinary graph. [Büchi's theorem and effective translation on infinite words](https://www.cs.toronto.edu/~wehr/buchis_theorem_relating_finite_automata_on_streams_and_S1S.pdf) ∎

One may enumerate all choices of finite alphabet, letter maps and bond formulas. This gives a negative semidecision procedure on the inputs admitting at least one witness of this form. The success certificate is finite even when the first word considered as a possible witness was aperiodic. Exhaustiveness for arbitrary unbounded classes would require a further structural implication. For example, bounded-degree classes admit no unbounded array of this form. A clique column, a nonempty bond or a nonmatching link yields finite induced subgraphs having a vertex of arbitrarily large degree. If all links are matchings and all columns and bonds are edgeless, each row is a path and the whole age has bounded clique-width. Proposition 3 detects the degree-three control by a different argument.

**Can vertex colours on these arrays encode an undecidable tiling problem?** Fix an ultimately periodic column word with an MSO-definable bond relation. Suppose its age $\mathcal A=\mathcal G^\delta$ is minimal hereditary of unbounded clique-width, meaning every proper hereditary subclass has bounded width. Given finitely many forbidden *vertex-coloured* graphs over a finite palette, consider the uncoloured graphs in $\mathcal A$ admitting a colouring avoiding that list. Boundedness of this class is decidable.

Indeed this class is hereditary, so its width is unbounded exactly when it equals $\mathcal A$. Equality is equivalent to colourability of the entire infinite array with the constraints. In one direction restrict the colouring. In the other direction form the finitely branching tree of permitted colourings of nested square prefixes, ordered by restriction. There is a node at every depth, so König's lemma gives a branch.

Every such colouring yields another permitted colouring that is constant on each column. In column 1 retain infinitely many rows of a single colour. Within them retain infinitely many rows of a single colour in column 2, and continue. Assign the selected colour to its entire column. To verify any finite pattern using columns up to $j$, realize its row order in the infinite set retained at step $j$. This simultaneously respects the selected colours in all those columns and every edge rule. Hence the pattern occurred in the initial colouring. The column-constant colour choices are unary predicates on the word. Guess them in MSO and use the weak-row-order occurrence test of Proposition 4 with the prescribed vertex colours included. Büchi emptiness now decides equality with $\mathcal A$. This applies, for example, to the bichain array identified below. It explains why adding an arbitrary finite palette to a minimal array of this kind still gives a terminating test.

### 6.3 A terminating test after a bounded number of adjacency changes between groups

Fix integers $q\ge1$ and $d\ge0$. Give each vertex one of $q$ colours, and choose a symmetric $q\times q$ bit matrix $M$. An *$M$-flip* toggles adjacency of distinct $x,y$ when $M_{c(x),c(y)}=1$. Write $\mathcal D_{q,d}(F)$ for the members of $\mathcal C_F$ obtainable by such a flip from a graph of maximum degree at most $d$. Colours and $M$ may differ between instances.

**Theorem 5.** Bounded clique-width of $\mathcal D_{q,d}(F)$ is decidable uniformly in $F,q,d$. For an unbounded slice the algorithm supplies a finite certificate and permitted graphs exceeding each label budget. In particular each fixed pair $q,d$ yields a terminating search for negative witnesses for Q47.

**The bounded case.** The class is hereditary by restricting its colouring. It has an effective $\mathrm{MSO}_1$ sentence: disjoin over the finitely many tables $M$, guess the colour sets forming a partition, and forbid a vertex with $d+1$ distinct neighbours in the flipped adjacency relation. Include $\varphi_F$. The proof of Theorem 2 uses only heredity and an effective $C_2\mathrm{MSO}_1$ sentence for the class. Thus Section 3 semidecides boundedness on this slice and extracts the assembly budget. Compiling the membership sentence at that budget gives a grammar for the slice.

**Working before the flip.** Fix $M$. For every $H\in F$ and every assignment of $q$ colours to $V(H)$, flip that coloured graph and place the result in a finite coloured list $P$. A coloured graph $G$ avoids $P$ as colour-preserving induced subgraphs exactly when its flip avoids $F$, since flipping is an involution and commutes with restriction. Across a cut the matrix of toggles factors through the $q$ colour indicators on each side, so has binary rank at most $q$. Cut rank, and hence rank-width, changes by at most $q$ in either direction. Since there are finitely many $M$, the slice has unbounded clique-width exactly when for one such list $P$ the underlying graphs of its degree-at-most-$d$ coloured models have unbounded clique-width.

Set $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$. A *theta* consists of three internally disjoint paths between the same two poles, with all paths of length at least two. Search all finite thetas $T$ of girth greater than $2m+6$. Take $B=T$ or $B=L(T)$ and try all $q$-colourings of $B$. The certificate test is finite for each candidate: require $\Delta(B)\le d$ and require the disjoint union of $m$ identically coloured copies of $B$ to avoid $P$.

**Why a certificate suffices.** For $n\ge3$ take a cover of $T$ with sheets indexed by $(i,j)\in(\mathbb Z/n)^2$. Lift its three pole-to-pole paths so that they connect the left pole on sheet $s$ to the right pole on sheets $s$, $s+(1,0)$ and $s+(0,1)$ respectively. Use a separate path interior for each lift. At every vertex, projection is a bijection on incident edges. Contracting the lifted first paths and suppressing the other path interiors gives the toroidal square grid. Its treewidth is at least $n-1$ by Section 5.2. Write $T_n$ for this cover and use $B_n=T_n$ or $B_n=L(T_n)$ according to the certificate, pulling colours back from $B$. The line-graph case also has unbounded treewidth: replace each edge-vertex in a bag of a decomposition of $L(T_n)$ by both its endpoints. Bags containing a given original vertex form a connected set, since its incident edges form a clique in the line graph. The resulting decomposition gives $\operatorname{tw}(T_n)+1\le2(\operatorname{tw}(L(T_n))+1)$.

Every connected induced subgraph on at most $m$ vertices in $B_n$ embeds, colours included, in $B$. For the vertex case its vertices lie in a radius-$m$ ball. For the line-graph case the endpoints of its edges lie in a radius-$(m+1)$ ball of $T_n$. Balls of this radius project isomorphically to the corresponding balls in $T$: the girth assumption makes the base ball a tree, and lifting the unique paths from its centre identifies its copy around the chosen lift. Incidence of selected edges is therefore preserved in both directions. For any set of at most $m$ vertices in $B_n$, put its different connected components into different copies of $B$. This realizes its entire induced coloured type, including the nonedges between components. The certificate thus implies $P$-avoidance of every $B_n$. Local isomorphism also preserves the degree bound. By [GW] and bounded degree, their clique-width is unbounded. The bound of $q$ on the change in cut rank gives unbounded width after flipping as well. To output a graph for budget $k$, compute rank-width on the successive finite flipped graphs until it exceeds $k$.

**Why the search finds a certificate.** Suppose permitted coloured graphs of degree at most $d$ have unbounded clique-width before the flip. Their treewidth is unbounded. Korhonen's induced grid theorem and wall corollary yield in these graphs induced subdivisions of arbitrarily large walls or line graphs of such subdivisions. Retain the colours on their vertices. [Korhonen, *Grid Induced Minor Theorem for Graphs of Small Degree*](https://arxiv.org/abs/2203.13233)

For any $b$, a sufficiently large such wall contains $b$ pairwise anticomplete induced thetas of girth greater than $2m+6$. Here is a direct construction in the interior of the elementary brick wall, with all horizontal edges and vertical edges from $(x,y)$ to $(x,y+1)$ whenever $x+y$ is even. Use the vertical zigzags on the strips $x\in\{-1,0\}$ and $x\in\{L,L+1\}$ between heights $0$ and $2h$, trimmed to endpoints on $x=0$ and $x=L$, respectively. Connect them by horizontal paths at heights $0,h,2h$. Take $h\ge3$ and $L>2m+6$. The two middle contacts are the poles. The three routes between them are induced and internally disjoint. There are no edges between path interiors since the horizontal rows are separated and only their end columns touch the strips. Translate copies of the rectangle with gaps of at least two columns and the same brick parity. Subdividing wall edges only lengthens the chosen paths. In a line graph of a subdivided wall, select the edge-vertices of each such theta to obtain pairwise anticomplete induced $L(T)$ patches.

There are finitely many possible sets of connected coloured induced types on at most $m$ vertices. Taking $b$ sufficiently large gives $m$ patches of the same type set. Choose one patch as $B$. Every induced type on at most $m$ vertices occurring in $m$ disjoint copies of $B$ occurs in the original permitted graph: assign each connected component to a distinct one of the selected patches and use equality of their type sets. Therefore $m$ copies of $B$ avoid $P$, and $B$ inherits the degree bound. This is a certificate in the enumeration. Running this search for all $M$ alongside the bounded-case search decides the slice. ∎

**A universal degree bound for witnesses.** For every $F$ and $q$, the following equivalence eliminates an unbounded integer quantifier:
\[
  (\exists d\ge0\quad \mathcal D_{q,d}(F)\text{ has unbounded clique-width})
  \quad\Longleftrightarrow\quad
  \mathcal D_{q,4}(F)\text{ has unbounded clique-width}.
\]
Indeed the certificates extracted in the proof are thetas or their line graphs. All their covers have maximum degree at most four before flipping, and use the same $q$ colours and the same flip table. The reverse direction takes $d=4$.

There is also a direct finite computation of the certificate search for fixed $q,d,F$. Encode the three paths of a theta as three finite words separated by delimiters, with two shared pole symbols identified by fixed positions in the encoding. Use one position per internal vertex in the theta case, or one position per edge in the line-graph case. Give each represented vertex its colour as a letter attribute. Adjacency is first-order definable in the word. For the theta it uses succession within a block and attachment of its ends to the pole positions. For its line graph the first edges of the three blocks form a clique, as do the last edges, and within a block consecutive edges are adjacent. Test the degree condition on these interpreted vertices. A finite counter truncated at $2m+7$ suffices to test girth, since each cycle length is a sum of two path lengths. Lengths at least two and the required format are regular conditions. Occurrence of a coloured forbidden graph in $m$ copies of the interpretation is a finite disjunction over assignments of its vertices to copies, followed by ordinary existential position tests within each copy. In particular disconnected obstructions are tested across copies. To obtain the finite-word automaton, mark the position of each variable with a separate bit. Order, equality, succession, colour and block-end tests are finite-state on the marked word. Boolean operations on the automata implement connectives, and projecting away a singleton mark implements existential quantification. Reachability supplies a word whenever its language is nonempty, and emptiness rules out the entire certificate family at this $q,d,M$. Equivalently, with $s$ states any nonempty language has an accepted word of length less than $s$ after eliminating epsilon transitions and using shortest paths. This bounds the certificate size effectively without a quantitative treewidth estimate in Korhonen's theorem.

**Limit of this test.** The finite list
\[
 F_{\rm bi}=\{C_3,C_5,C_7,P_7,C_6,3K_2\}
\]
defines the bichain graphs. They have unbounded clique-width and every proper hereditary subclass has bounded clique-width. They include every half-graph, with cross edges $a_i b_j$ for $i\le j$ and no edges within either side. [Atminas, Brignall, Lozin and Stacho, *Minimal classes of graphs of unbounded clique-width defined by finitely many forbidden induced subgraphs*](https://www.rbrignall.org.uk/papers/bichain-min.pdf)

Fix $q,d$ and take a half-graph of order $2q^2(d+2)$. In every colouring some $d+2$ indices have the same ordered pair of colours $(c(a_i),c(b_i))$. The table acts uniformly on cross pairs from these indices. Without a cross toggle, the earliest selected $a_i$ has at least $d+2$ neighbours. With a cross toggle, the latest selected $a_i$ has at least $d+1$. Thus the half-graph lies outside $\mathcal D_{q,d}(F_{\rm bi})$. This slice is a proper hereditary subclass and hence has bounded width. Searching over all $q,d$ in Theorem 5 cannot certify unboundedness for this one finite input. The bichain array in Table 1 of Brignall and Cocks uses alternating link types and bonds specified by order and parity, so Proposition 4 does certify this input.

### 6.4 Reducing the general decision to monadically dependent classes

A graph class is *monadically independent* if one first-order transduction, using finitely many freely chosen unary colours, can produce every finite graph from members of the class. Otherwise it is *monadically dependent*. Bounded clique-width implies monadic dependence. Indeed bounded clique-width classes are contained in MSO transductions of trees, and the image of trees under such a transduction has bounded clique-width. Compose with the proposed first-order transduction and use unbounded clique-width of the subcubic examples in Section 5.2. [Courcelle and Oum, §§5–6](https://www.labri.fr/perso/courcell/Textes1/BC-Oum%282007%29.pdf)

**Proposition 6.** For a finite forbidden list, monadic independence is semidecidable, with a finite certificate of unbounded clique-width. Consequently a decision procedure for Q47 under the sole promise that $\mathcal C_F$ is monadically dependent would give a decision procedure on all inputs.

**Proof.** Use the induced-subgraph characterization by Dreier, Mählmann and Toruńczyk in its formulation with flips between entire layers. A hereditary class is monadically independent precisely when for some $r\ge1$, at every order $n$ it contains a flipped star, clique or half-graph $r$-crossing, or a comparability grid. For fixed $r$ there are only three crossing types and finitely many symmetric flip tables on their $r+2$ layers. The comparability grid has no table. Each fixed choice at order $n$ embeds inducedly at every greater order. Thus one choice works for all orders whenever their union works for all orders. [Dreier, Mählmann and Toruńczyk, *Flip-Breakability*](https://arxiv.org/abs/2403.15201) · [Layer definitions and the layerwise statement, §§2.2 and 7.3](https://media.suub.uni-bremen.de/bitstream/elib/8304/3/maehlmann-thesis.pdf)

For a fixed choice, a *single order* $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$ tests all orders. The two sets of crossing roots have one coordinate each, $a_i$ or $b_j$. Each of the $r$ interior layers has a vertex $(i,j)$ for every pair of indices. In a star crossing these layers are the interiors of the subdivided $a_i b_j$ paths. The clique version completes each root's first or last neighbours to a clique. The half-graph version uses comparisons $i\le i'$ and $j\le j'$ for root-to-end adjacencies. For all three, an increasing renumbering of the first indices and an independent increasing renumbering of the second indices preserve all pair types when layers are kept fixed. Layerwise flips preserve this invariance. The same argument works for the comparability grid, where adjacency is comparability in the coordinatewise order on pairs. Any induced copy of $H$ uses at most $m$ distinct first coordinates and at most $m$ distinct second coordinates. Compress each list in its own order into $[m]$. This yields the same copy at order $m$. Thus the finite graph at order $m$ is permitted exactly when all orders are permitted.

Enumerate $r$ and the choices at that $r$, and test the graphs at order $m$. A success certifies the full infinite family, hence independence and unbounded clique-width. Every independent input eventually succeeds. For any proposed budget Theorem 2 now finds a permitted counterexample.

For the last assertion run three searches concurrently: positive synthesis from Section 3, the independence search, and the proposed promise algorithm. Return a positive decision only upon successful synthesis. Return a negative decision upon a certificate of independence or a negative answer from the promise algorithm. A false negative is impossible because every bounded input satisfies the promise. An unbounded dependent input receives its negative answer from the promise algorithm. An independent input receives its certificate even if the promise algorithm gives an arbitrary answer or fails to halt there. The reverse reduction is restriction of a total solver to the promise. ∎

The narrower promise still admits both outcomes. Cographs supply the bounded case. Classes of fixed maximum degree are monadically dependent (indeed nowhere dense classes are monadically stable), and the degree-three control has unbounded width. Proposition 3 handles that example. No proof here covers every monadically dependent unbounded class by the certificates in Sections 6.1–6.3. [Mählmann, *Monadically stable and monadically dependent graph classes*, introduction and §2](https://media.suub.uni-bremen.de/bitstream/elib/8304/3/maehlmann-thesis.pdf)

### 6.5 Forgetting the edges within each side of a partition

For a hereditary class $\mathcal C$, let $M(\mathcal C)$ consist of the matrices $A_G[X,Y]$ for all $G\in\mathcal C$ and all disjoint vertex sets $X,Y$. The rows and columns may be ordered arbitrarily. Measure the width of a matrix by the clique-width of its bipartite incidence graph, with one vertex per row and column. A submatrix is obtained by deleting rows and columns. The question here is whether one could pass from an ordinary finite forbidden list to finite forbidden submatrices, keeping all possible cross-part adjacencies and preserving the bounded-width verdict.

**Proposition 7.** There is an effectively specified finite list $F_*$ of ordinary graphs with $\operatorname{cw}(G)\le31$ for all $G\in\mathcal C_{F_*}$ such that **every** class defined by finitely many forbidden submatrices and containing $M(\mathcal C_{F_*})$ has unbounded width. This holds for order-preserving submatrix tests as well as tests up to independent row and column permutations.

**Width of the actual matrices.** For any graph of clique-width at most $k$, each cross-part graph has clique-width at most $2k$. Restrict first to $X\cup Y$, then carry the side as a second coordinate of each temporary label. Translate a join of labels $i,j$ into the two joins $(i,X),(j,Y)$ and $(i,Y),(j,X)$, and translate each relabelling on both sides. Thus the actual matrices in the example have bounded width as well.

**An ordinary finite list.** Let $\mathcal K$ consist of graphs with a partition into a clique $A$ and an independent set $B$ for which at most one vertex has three or more neighbours on the opposite side. Restricting a passing partition proves heredity. We first show that every graph outside $\mathcal K$ has an induced subgraph outside $\mathcal K$ on at most $L=8(1+8+8^2)=584$ vertices.

A nonsplit graph already has one on at most five vertices by the split graph characterization. Otherwise fix one split partition $(A,B)$. Any other split partition moves at most one vertex out of $A$ and at most one out of $B$, since two vertices making either move would have to be both adjacent and nonadjacent. This also holds for split partitions of an induced subgraph relative to the restricted reference partition. [Földes and Hammer, Theorem 1](https://doi.org/10.4153/CJM-1977-069-1)

Starting with no moves, form a tree of trials. At a node use precisely the moves recorded there. The resulting partition fails. Record either two vertices violating the clique or independent-set condition, or two vertices each with three opposite-side neighbours together with those neighbours. In either case the witness has size at most eight. Branch on each witness vertex that can still be moved in an unused direction, adding that move permanently. The depth is at most two. Let $S$ be the union of the recorded witnesses, of size at most $L$. If $G[S]$ had a passing partition, follow its moves down this tree. At each node consistent with its moves, it must move one more witness vertex since the recorded failure persists on $S$. This cannot continue beyond depth two. Thus $G[S]\notin\mathcal K$.

Use the following finite list:

\[
 F_*=\{H:\ V(H)=[s],\ 1\le s\le3L,\ H\text{ connected},\ H\notin\mathcal K\}.
\]

This specifies an edge-set enumeration with a terminating partition test on each graph. Its avoidance class consists exactly of graphs whose connected components belong to $\mathcal K$. Indeed, a connected component outside $\mathcal K$ either contains an induced $P_5$ (itself outside $\mathcal K$ because it contains $2K_2$), or has diameter at most three. In the latter case choose a bad induced subgraph on at most $L$ vertices and connect its vertices to one of them by shortest paths. The resulting vertex set has size at most $3L$ and induces a connected graph still outside $\mathcal K$. The converse follows from connectedness of every forbidden graph and heredity of $\mathcal K$.

For a member of $\mathcal K$, first retain only the edges across a passing partition. After omitting the exceptional vertex, if present, the result is a disjoint union of paths, cycles and isolated vertices. Its rank-width is at most two: order each component along its path or cycle and concatenate the orders. The matrix across each prefix has rank at most two, and the singleton cuts of the corresponding caterpillar decomposition have rank at most one. Restoring one vertex increases rank-width by at most one (Section 2). Completing $A$ to a clique adds on each cut a binary matrix of rank at most one, the outer product of the indicators of $A$ on its two sides. Rank-width is therefore at most four. The width comparison [OS] gives clique-width at most $2^5-1=31$, and disjoint union preserves that bound.

**What every finite approximation admits.** Consider any bipartite forest $T$ of maximum degree three with at most one degree-three vertex per component. Choose either bipartition on each component and any row and column orders. Complete the row vertices to a clique separately in each component. Each resulting component belongs to $\mathcal K$ with the displayed partition, so the chosen matrix of $T$ lies in $M(\mathcal C_{F_*})$.

Let $m\ge1$ bound the total number of rows and columns of each forbidden matrix of a proposed superclass. In the subcubic graph $W_n$ of Section 5.2 replace each edge by a path of even length greater than $m$, with distinct fresh interiors. The resulting graph $U_n$ is bipartite, has girth greater than $m$, and distinct degree-three vertices are at distance greater than $m$. Every induced subgraph on at most $m$ vertices is therefore one of the forests just treated, with its inherited sides and orders. Consequently the matrix of $U_n$ avoids every proposed forbidden submatrix. Contracting the subdivided paths gives $W_n$ as a minor. As in Section 5.2, $\operatorname{tw}(U_n)\ge n-1$ and the degree bound gives $\operatorname{cw}(U_n)\ge n/9$. Taking $n$ arbitrarily large proves the proposition. ∎

This obstruction applies even if the putative translation only seeks a bounded-width **upper** approximation for a positive input. A matrix encoding that also records the within-part graphs or restricts the choice of partitions has a different proof obligation.

### 6.6 An arithmetic test for powers of cycles and their irrational limits

Write $P(n,d)$ for the graph on $\mathbb Z/n$ in which distinct points at cyclic distance at most $d$ are adjacent. The noncomplete cycle powers have $n\ge3$ and $1\le d$ with $2d+1<n$. Complete graphs have bounded width and may be set aside. For $0<a<1/2$ let $\mathcal A_a$ be the finite graphs obtained from distinct points of the circle $\mathbb R/\mathbb Z$, with adjacency at circular distance less than $a$. Require every pairwise distance to differ from $a$ so that every configuration persists under sufficiently small perturbations.

**Theorem 8.** For every finite ordinary forbidden list $F$ the following are equivalent and decidable.

1. The permitted powers of cycles have unbounded clique-width.
2. For some irrational $a\in(0,1/2)$, $\mathcal A_a\subseteq\mathcal C_F$.

On success one can return an algebraic irrational $a$ and a permitted power exceeding each requested budget. On failure one can compute a width bound for all permitted powers. Moreover, for each fixed irrational $a$, every proper hereditary subclass of $\mathcal A_a$ has bounded clique-width.

**The two graph steps that witness unbounded width.** Suppose $n\to\infty$ and $d/n\to a$ irrational in $(0,1/2)$. From $P(n,d)$ a fixed first-order interpretation on the same vertices recovers the graph with steps $\pm1,\pm d$ for all sufficiently large $n$. The closed neighbourhood of each vertex is a cyclic interval of $2d+1$ points. For vertices at cyclic distance $h$, the symmetric difference of their intervals has size $2\min(h,2d+1,n-2d-1)$, by counting the overlap of an interval and its translate (or their complements). Eventually both interval and complement have at least two points. Symmetric difference of size two therefore defines the unit step. Among vertices of the closed interval around $x$, precisely its two endpoints have a unit-step neighbour outside that interval. This defines the steps from $x$ to $x\pm d$.

For each fixed $t$, $(i,j)\mapsto i+jd\bmod n$ embeds the $t\times t$ grid as a subgraph of this interpreted graph for all sufficiently large $n$. Otherwise some fixed nonzero pair $(u,v)$ with $|u|,|v|<t$ would satisfy $u+vd\equiv0\bmod n$ infinitely often. If $v=0$ this is impossible for $n>|u|$. Otherwise the bounded integers $(u+vd)/n$ would have a constant subsequence converging to $va$, a contradiction. The interpreted graphs have maximum degree four and unbounded treewidth by the grid lower bound in Section 5.2. Hence [GW] gives unbounded clique-width. Fixed first-order interpretations preserve bounded clique-width by [CO], so the original powers also have unbounded width. For (2) take $d=\lfloor na\rfloor$. Regular $n$-gons are admissible configurations because their distances are rational. Enumerate these powers and compute rank-width until it exceeds the proposed budget.

**Decision and the converse.** Occurrence of any $H\in F$ in the circle model is described by strict rational linear inequalities after choosing a cyclic ordering of its vertices and choosing which way around the circle each adjacent pair has distance less than $a$. For a nonedge both directed distances must exceed $a$. One point may be fixed at zero. Project out the point coordinates and take the union over choices of orders and arcs. This computes the permitted slopes for (2) as the complement in $(0,1/2)$ of a finite union of open intervals with rational endpoints. Empty and singleton patterns have their usual vacuous pair tests. An irrational is available exactly when the permitted set contains an interval of positive length.

To verify that this test detects *all* unbounded families of permitted powers, let $S$ be the set of permitted integer pairs $(n,d)$ in the noncomplete range. It is Presburger-definable. For each forbidden $H$ quantify distinct integer positions in $[0,n-1]$ and test each pair by its absolute difference $h$: adjacency is $h\le d$ or $n-h\le d$. Negate the occurrence formulas. Thus $S$ is effectively a finite union of sets $b+\sum_i\mathbb N v_i$ with nonnegative integer period vectors. For effectivity one can also enumerate semilinear descriptions and check equivalence to the formula by Presburger arithmetic until one succeeds. [Ginsburg and Spanier, *Semigroups, Presburger formulas, and languages*](https://msp.org/pjm/1966/16-2/pjm-v16-n2-p09-p.pdf)

If a component has two nonproportional periods, their first coordinates are positive since $2d+1<n$. Their slopes enclose an irrational $a$. Positive combinations of the periods give a sequence in $S$ with $n\to\infty$ and $d/n\to a$, by rounding coefficients along a ray of slope $a$ in the interior of their cone. Every configuration in $\mathcal A_a$ embeds in the powers along this sequence eventually: round its positions to the nearest $n$-gon vertices and use the positive minimum margin from the threshold and between distinct points. Since every power on the sequence is permitted, $\mathcal A_a\subseteq\mathcal C_F$.

Otherwise each infinite component lies on a line $qd=pn+c$ with fixed integers $q\ge1,p,c$ computable from its periods and base point. The following bound also treats rational limiting slopes $0$ and $1/2$. For a vertex $x\in[0,n-1]$ put $qx=b_x n+r_x$ with $0\le b_x<q$, $0\le r_x<n$. Order vertices by $r_x$, breaking ties arbitrarily. At a nontrivial prefix cut write $s$ for the largest residue on the left and $D=|c|$. For a left vertex with $D<r_x<s-D$ and any right vertex $y$, the difference $r_y-r_x$ belongs to $(D,n-D)$. Adjacency amounts to
\[
  |(b_y-b_x)n+(r_y-r_x)-jqn|\le pn+c
\]
for some integer $j$, by cyclic distance. All thresholds for the difference have the form $\ell n\pm c$. None lies inside $(D,n-D)$, so these rows depend only on $b_x$. The exceptional left residues lie in $[0,D]$ or $[s-D,s]$, with at most $q$ vertices per residue. Each prefix cut therefore has binary rank at most $q+2q(D+1)$. The caterpillar decomposition adds only singleton cuts. This computes a width bound by [OS]. Singleton components are finite and can be tested directly. Taking a maximum proves (1) implies (2) and supplies the promised bound on failure.

**Why one omitted configuration bounds an entire irrational-slope subclass.** Fix irrational $a$ and $H\in\mathcal A_a$. A realization of $H$ has disjoint small open arcs about its points such that taking one point from each arc always gives $H$. It follows that any $H$-free configuration has an empty arc of a fixed positive length. The empty pattern leaves the subclass empty. For any other $H$, choose a smaller length $\epsilon$ than the length of each test arc and than both $a$ and $1-2a$. By rotating the configuration one can assume a fixed open interval $I$ of length $\epsilon$ is empty.

Let $R(x)=x+a\bmod 1$. Every orbit hits $I$ in bounded forward time, uniformly in its starting point: the backward translates of $I$ form an open cover by density of irrational rotation, and the circle is compact. The same holds in reverse time. Partition $I$ into intervals $J$ of constant first positive return time $h_J$. There are finitely many since return time is bounded by some $N$ and the relevant cutpoints are among translates of the two endpoints of $I$ through at most $N$ steps. The intervals $J,RJ,\ldots,R^{h_J-1}J$ over these bases partition the circle up to finitely many endpoints: for a point outside $I$, trace its orbit backwards to the most recent visit to $I$. Distinct levels have disjoint interiors. Endpoint vertices can be set aside and restored using the one-vertex bound in Section 2.

Only levels outside $I$ carry vertices. Write $x=R^j u$ in one such level, $u\in J$. The two boundaries of the adjacency arc of $x$ are $R^{-1}x$ and $Rx$. Each is either inside the empty interval or on an adjacent level of this same base at base coordinate $u$. Thus between any two occupied levels adjacency is constant or determined by comparing their base coordinates. Indeed the threshold cannot change on a pair of intervals unless one of those two boundaries is crossed, and on consecutive levels its location is exactly the translate of $u$. Within a level the points form a clique since its length is at most $\epsilon<a$. Order vertices by base coordinate on $I$. Keep one label per occupied level and use another set of labels for the current group of equal coordinates, which has at most one vertex per level. The comparison rule determines every join from this group to earlier labels and within the group. Merge its labels into the level labels and continue. This bounds clique-width uniformly for all configurations omitting $H$. Every proper hereditary subclass omits some such $H$, proving minimality. ∎

The cycle test and the degree-three control detect different witnesses. In maximum degree three the only noncomplete powers of cycles have $d=1$, and hence bounded width. The ambient class still contains the walls of Section 5.2. Theorem 8 does not supply a completeness result for arbitrary permitted graphs.

### 6.7 Compiling forbidden patterns on coloured bipartite graphs into an ordinary list

A possible source problem for an undecidability reduction uses a bipartite graph with row colours $1,\ldots,p$ and column colours $1,\ldots,q$, where $p,q\ge1$ are finite input parameters. A pattern specifies its sides, the colour of every vertex and all its cross adjacencies. An occurrence is an induced copy respecting sides and colours. Vertex orders and implicit cells carrying extra data are outside this specification. Width means the clique-width of the bipartite graph; requiring the colours in its final labels changes boundedness by at most a fixed label factor.

**Theorem 9.** From any finite list $D$ of these patterns one can compute a finite list $F_D$ of ordinary simple graphs such that bounded clique-width of the $D$-avoiding coloured bipartite graphs is equivalent to $B(F_D)$. The algorithm enumerates ordinary edge sets up to an explicit order bound. In particular a reduction using this source language need only prove its two width implications for *all* the permitted coloured matrices. This goes in the opposite direction to the obstruction in Section 6.5.

**Encoding.** For each matrix, keep every cross edge. Put an edge between two rows exactly when their colours agree, and between two columns exactly when their colours differ. Let $\mathcal K_D$ consist of all resulting ordinary graphs of permitted matrices. It is hereditary. For any displayed encoding, the change to a cut matrix has rank at most $p+q$. Each row-colour clique contributes an outer product. The column-side change is a sum over the $q$ colours of the left indicator of that colour times the right indicator of the other column colours. Thus rank-width changes by at most $p+q$ in either direction on the same vertex set. Every permitted matrix has an encoding, and every graph in $\mathcal K_D$ has a permitted decoding. The width comparison [OS] gives the asserted equivalence even when the decoding is ambiguous.

**Failure with the two sides fixed.** A proposed row side must be a disjoint union of at most $p$ cliques. Failure is witnessed by an induced $P_3$ or $p+1$ pairwise nonadjacent vertices. Indeed a connected nonclique has an induced $P_3$ on a shortest path. The complement of the proposed column side must pass the analogous test with $q$. If both pass, the row components and the components of the column complement are exactly the nonempty colour classes on their respective sides. They can be assigned distinct names in at most $p!q!$ ways. If every naming fails, take one occurrence of a pattern of $D$ for each naming and take their union. Any naming on the union extends to a naming of the components on the full sides: a surviving part of a component is still a clique in its corresponding graph, and distinct components stay distinct. Therefore the union is already a witness of failure with these sides fixed. In all cases the witness has size at most
\[
 w=\max(3,p+1,q+1,m\,p!q!),\qquad m=\max(\{1\}\cup\{|V(H)|:H\in D\}).
\]

**Allowing the sides to vary.** Let $G$ be a nonempty induced-minimal graph outside $\mathcal K_D$. Pick $v$ and take sides from a passing decoding of $G-v$, provisionally placing $v$ on the row side. In any passing decoding of *any restriction* of $G$, at most $pq$ vertices of $G-v$ can move from reference rows to new columns: each of $p$ reference cliques meets each of $q$ new independent sets in at most one vertex. At most $pq$ move the other way by the same argument. Counting $v$, at most $L=2pq+1$ side changes are possible on a restriction with a passing decoding.

Form a tree starting with the reference sides on $G$. At each node make precisely the changes chosen on its path. Record a fixed-side witness of size at most $w$ as above, since $G$ has no passing decoding. Before depth $L$, branch on each witness vertex that has not already been moved, permanently changing its side. Let $S$ be the union of all recorded witnesses. A passing decoding of $G[S]$ would have to change at least one vertex of the root witness. At a node following its changes, it must change a further witness vertex, since the recorded failure depends only on the sides on that witness. At depth $L$ this would exceed the proved bound. Hence $G[S]$ fails, and by minimality $V(G)=S$. Set
\[
 N=w\sum_{j=0}^{L}w^j .
\]
Output every graph on $[s]$, $0\le s\le N$, for which exhaustive assignment of row and column colours finds no passing decoding. This includes the empty obstruction if applicable. Heredity and the minimal-obstruction bound give $\mathcal C_{F_D}=\mathcal K_D$. ∎

For instance, if some row/column colour pair permits all bipartite graphs on those two colours alone, its typed class already contains all bipartite walls. The encoding preserves unbounded width on that pair regardless of constraints involving further colours. This is an immediate test of whether a proposed computation leaves unconstrained data when its other vertices are absent.

### 6.8 What a circle-graph obstruction decides

**Proposition 10.** From a finite list $F$ and a circle graph $J$, one can decide whether some permitted graph has $J$ as a vertex-minor. On success one can return an induced-minimal such host. On failure one can return a uniform clique-width bound for the permitted class.

**Proof.** Write $P_J$ for the effective vertex-minor sentence from [CO]. The grid theorem for vertex-minors bounds the rank-width of graphs satisfying $\neg P_J$ by a constant depending on $J$. One can compute a sufficient constant $b$: run the increasing-bound test of Section 2 on the hereditary sentence $\neg P_J$. The proof of Theorem 2 only uses heredity, the one-vertex inequality and an effective automaton for the input condition, so applies verbatim. The grid theorem guarantees termination. [Geelen, Kwon, McCarty and Wollan, *The grid theorem for vertex-minors*, Theorem 1.1](https://arxiv.org/abs/1909.08113)

In an induced-minimal host every single-vertex deletion satisfies $\neg P_J$, so the host has rank-width at most $b+1$, including the empty-host case. Compile the conjunction of $P_J$, the input avoidance sentence and the assertion that every vertex deletion fails $P_J$ to an automaton at budget $2^{b+2}-1$. Any permitted host contains an induced-minimal permitted host. Automaton emptiness therefore answers the question exactly, and an accepting term supplies a minimal host. On failure every permitted graph has rank-width at most $b$, giving budget $2^{b+1}-1$. ∎

In particular, $B(F)$ is equivalent to the omission of **some** circle graph from the vertex-minors of the class. The converse direction here uses the unbounded rank-width of circle graphs and monotonicity under vertex-minors. Even for two forbidden graphs on $m$ vertices, the smallest omitted circle vertex-minor can have order exponential in $m$. Take $F=\{K_m,\overline{K_m}\}$. Ramsey's theorem bounds the order of every permitted graph. For $n=\lfloor 2^{(m-1)/2}\rfloor$, the expected number of forbidden copies in the uniform random graph on $n$ vertices is $2\binom{n}{m}2^{-\binom m2}\le 2/m!$. With probability tending to one this same random graph contains every graph on $\lfloor c\sqrt n\rfloor$ vertices as a vertex-minor, for an absolute $c>0$, by the random vertex-minor universality theorem. For large $m$ both events (avoidance and universality) therefore hold in one host. It contains every smaller target as a vertex-minor by restriction. Thus any uniform cutoff for Proposition 10 must sometimes exceed $\lfloor c\sqrt n\rfloor$, of order $2^{m/4}$. Existence of a computable cutoff is still open in this argument. [*Almost All Graphs Are Vertex-Minor Universal*, APPROX/RANDOM 2026](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.APPROX/RANDOM.2026.38)

There is an exact test when the permitted class is vertex-minor closed, and the promise itself is decidable. Put $m=\max(\{0\}\cup\{|V(H)|:H\in F\})$. Test each permitted graph on at most $m+1$ vertices for closure under one local complementation. A violation in a larger $G$ gives a forbidden induced copy after complementing at $v$. Restrict $G$ to that copy together with $v$. The local complementation has the same effect on the copy inside the restriction. Heredity supplies the other vertex-minor operation, deletion. For a class passing the test, boundedness is equivalent to $F$ containing a circle graph. Such an obstruction is excluded even as a vertex-minor. If $F$ contains no circle graph, every circle graph is permitted by induced heredity of chord representations. Recognition of a finite circle graph here can simply enumerate cyclic orders of paired chord endpoints.

### 6.9 Undecidability with a promised finite basis supplied by a logical description

**Proposition 11.** Fix the class $\mathcal B$ of bichain graphs. Given an $\mathrm{MSO}_1$ sentence promised to define either $\mathcal B$ or $\mathcal B\cap\operatorname{Forb}_{\rm ind}(H)$ for a single $H\in\mathcal B$, boundedness of clique-width is undecidable. There is no computable translation of all such sentences into finite ordinary forbidden lists defining the same class. With the actual list in hand, boundedness under this very promise is decidable.

Here is a construction proving the promise, including the single additional obstruction. Use the graphs $Z_{2s,s}$ of Atminas, Brignall, Lozin and Stacho. Write their columns as $o_1,e_1,\ldots,o_s,e_s$, each with rows $1,\ldots,s$. An odd vertex in $o_i$ sees an even vertex in $e_i$ exactly when its row is strictly larger. A vertex in $e_i$ sees one in $o_{i+1}$ exactly when its row is at most the other's. Between nonconsecutive columns the only edges go from an earlier even to a later odd column. These graphs belong to $\mathcal B$ by restriction of square $Z$-grids. The class has a fixed finite induced basis, unbounded width, and bounded width in every proper hereditary subclass. [Atminas et al., *Minimal classes of graphs of unbounded clique-width defined by finitely many forbidden induced subgraphs*, Theorem 1.1 and §3.2](https://www.rbrignall.org.uk/papers/bichain-min.pdf)

**Recovering the square with vertex-set quantifiers.** The following finite tests on guessed unary predicates define an exact presentation of this family. Mark the first-row anchors, the odd columns and the eight column residues modulo eight. On the anchors, the edge $e_i o_j$ means $i<j$. Order the odd anchors by increasing inclusion of their neighbourhoods among even anchors, and the even anchors by decreasing inclusion of their neighbourhoods among odd anchors. Put an even anchor before an odd one exactly when adjacent. Require the resulting relation to be a strict linear order alternating odd and even, starting odd and ending even, with at least one pair. For each vertex require a unique anchor of the same residue and parity whose neighbourhood on the anchor set differs from its own in at most one element. Require each anchor to belong to its own fibre. These requirements hold on the displayed graphs: changing row in a column can change adjacency to at most one first-row anchor, whereas two distinct anchors of the same residue have neighbourhoods differing in at least four positions.

Within each odd fibre order the vertices by increasing inclusion of their neighbourhoods in the paired even fibre. Within each even fibre use decreasing inclusion into the paired odd fibre. Require strict linear orders, with each fibre's anchor least. Across successive fibres define the image of $x$ to be the least nonneighbour in the next fibre for an odd-to-even step and the least neighbour there for an even-to-odd step. Require these maps to be total order-preserving bijections. On the displayed graphs they preserve the row index. Their forward transitive closure is definable in $\mathrm{MSO}_1$: $y$ is reachable from $x$ exactly when every vertex set containing $x$ and closed under these steps contains $y$. We can now compare rows in any two fibres by transport to the later fibre. Require the original graph's adjacency on every pair to agree with the displayed $Z$ rules. Finally mark one diagonal vertex in each odd fibre, least in the first and greatest in the last. In successive odd fibres require the new diagonal vertex to be the immediate row successor of the transported previous diagonal vertex. Consequently $s$ pairs of fibres have exactly $s$ rows, also when $s=1$. These tests accept precisely the graphs $Z_{2s,s}$ up to isomorphism: indexing the recovered fibres and their finite linear orders gives the required isomorphism. All guesses involved a fixed finite number of sets. The orders, inclusion tests and bijections are defined binary predicates, so there is no quantification over binary relations.

**Forcing a single obstruction.** Use deterministic machines started on a blank, one-way infinite tape with a left boundary. Effectively add to the square tests a computation on the odd fibres, with fibre $i$ representing time $i-1$ and the rows representing tape positions. Guess one vertex set per tape symbol and state, require exactly one symbol per cell and a unique head with state per fibre, and prescribe the blank initial configuration with the head on the first cell. Between consecutive times the transition table determines the written symbol, new state and adjacent or stationary head position. Require other symbols to agree under row transport and forbid a move beyond the right boundary. Require the last fibre to be the first halting configuration. These are finite first-order checks on the marked square. At time $t$ a run uses at most $t+1$ cells, so the right boundary preserves every genuinely halting run on its $(t+1)$-square. Conversely any square passing these checks agrees step for step with the actual computation. Thus the resulting sentence $\theta_M$ has no finite models if $M$ never halts and has precisely $Z_{2(t+1),t+1}$ up to isomorphism if it first halts at time $t$.

Form the hereditary sentence asserting membership in $\mathcal B$ and that no induced vertex subset satisfies $\theta_M$, by relativizing all its quantifiers. Its class is $\mathcal B$ on nonhalting and the proper hereditary subclass omitting that one $Z$-grid on halting. Minimality of $\mathcal B$ proves the claimed width equivalence. If an algorithm instead returned any equivalent finite list $D$, one could test whether any member of $D$ belongs to $\mathcal B$, using its fixed finite basis. Under the promise this happens exactly in the proper-subclass case, deciding halting. This same membership test is the width decision when $D$ actually is the input. ∎

The missing list in this reduction is therefore an essential loss of information: no procedure can extract even a redundant equivalent list for its promised instances. A reduction for Q47 could still construct a different class with the same boundedness answer.

### 6.10 Deciding when connected forbidden patterns suffice

For a finite list $F$ with no empty obstruction, let $A(F)$ consist of the graphs all of whose connected components belong to $\mathcal C_F$. It is the least hereditary class closed under disjoint union containing $\mathcal C_F$. It has bounded clique-width exactly when $\mathcal C_F$ does, since disjoint union reuses the same label budget across components. Any finite list defining $A(F)$ can be reduced to connected obstructions: an induced-minimal graph outside $A(F)$ must be connected. The issue is whether this class has a finite list at all. A long path joining two triangles illustrates why taking connected extensions of a forbidden graph need not give bounded orders. [Ding, Weber and Xia, *On extending induced subgraphs*, introduction and §2](https://arxiv.org/html/2610.17598v1)

**Proposition 12.** Put $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$ and $b=5m(2m+4)$. One can decide whether $A(F)$ is finitely induced-forbidden by testing graphs of exactly $b+1$ vertices. In the finite case every minimal obstruction has order at most $b$ and one can return the actual list. In the infinite case one can return a connected obstruction and a bridge to subdivide repeatedly, yielding minimal obstructions of every order from $b+1$ onwards.

**Minimality test.** A nonempty connected graph $G$ is a minimal obstruction exactly when it contains a member of $F$ and every proper connected induced subgraph avoids $F$. It suffices to check the single-vertex deletions that leave a nonempty connected graph. Indeed any nonempty proper connected vertex set can be extended one adjacent vertex at a time until only one vertex of $G$ is missing. Disconnected induced subgraphs are tested component by component. The empty graph belongs to $A(F)$.

**A bounded set of vertices outside the long paths.** In a minimal obstruction choose the vertices $S$ of one forbidden copy, so $|S|\le m$. Assume $G$ has at least two vertices. Every vertex that is not a cut vertex belongs to $S$, since otherwise deleting it preserves connectedness and the forbidden copy. Form the block incidence tree with nodes for all vertices and all blocks of $G$, including bridges as two-vertex blocks. A block node is joined to the vertices it contains. This is the usual block-cut tree with non-cut vertices attached as leaves. All its leaves are in $S$. Thus the sum of $\deg(u)-2$ over nodes of degree at least three is at most $m-2$, by the degree sum of a tree. In particular all blocks of order at least three have at most $3(m-2)$ vertex incidences in total, since $d\le3(d-2)$ for $d\ge3$.

Let $X$ contain $S$, the vertices of these larger blocks and every original vertex whose incidence-tree degree is at least three. Then $|X|\le5m$. Every vertex outside $X$ has degree two in $G$, with both incident edges bridges. Each component of $G-X$ is consequently a path with its two ends attached to distinct vertices of $X$ (a singleton has two distinct attachment neighbours). These paths give a forest on $X$ after contracting each to a single edge between its attachments. A cycle, including a pair of parallel edges, would contradict the bridge condition. Thus there are fewer than $|X|$ paths. If $|V(G)|>b$, one of them has at least $2m+4$ internal vertices between its attachments.

**Changing a path length preserves minimality.** Vary the number of internal vertices of this bridge path, keeping its attachments fixed. All internal vertices are cut vertices, the cut status of every outside vertex is unchanged, and $S$ continues to induce the same forbidden graph. For each non-cut vertex $z$ outside the path compare the graphs after deleting $z$ at two consecutive path lengths. Even if $z$ is an attachment, the remaining consecutive internal positions are still a path. When the shorter length is at least $2m+2$, the two graphs have exactly the same induced types of order at most $m$. In the longer graph any choice of at most $m$ vertices misses two consecutive internal positions, since a sequence without consecutive omissions has length at most $2m+1$. Suppressing one of those positions leaves adjacency among all chosen vertices unchanged. In the shorter graph one can subdivide an edge between two omitted internal positions with the same effect. Reindexing the internal path identifies these changes with the other graph in the comparison. Thus all the non-cut-vertex deletions still avoid $F$. By the minimality test, increasing or decreasing the original length by one gives another minimal obstruction.

Enumerate all graphs of order $b+1$ and apply the minimality test. From a success the long path can be lengthened indefinitely. Conversely any minimal obstruction of order greater than $b+1$ can be shortened by one, reapplying the argument until order $b+1$ is reached. If the test fails, enumerate minimal obstructions up to $b$ to obtain the promised finite list. If the original $F$ contains the empty graph, Q47 already has its empty-class grammar. ∎

**Why a bounded-width connected approximation can also fail, in either complement convention.** Let $\mathcal U$ consist of graphs of maximum degree at most three with at most one vertex of degree three. This is specified by the ordinary list of all graphs on at most eight vertices failing the condition. Degree at least four has a five-vertex witness, and two vertices of degree at least three together with their chosen neighbours use at most eight vertices. Removing the possible degree-three vertex leaves maximum degree at most two. Such graphs have rank-width at most two by ordering the path and cycle components as in Section 6.5. The one-vertex inequality bounds rank-width in $\mathcal U$ by three.

Take $\mathcal V=\mathcal U\cup\overline{\mathcal U}$, where the bar denotes taking complements of all members. This is a concrete bounded-width, self-complementary Q47 input: output all graphs on at most sixteen vertices outside both classes. A graph outside the union contains the union of one witness of order at most eight for each failure. Complementation changes each binary cut rank by at most one. Every connected tripod forest belongs to $\mathcal U$. Hence every disjoint-union-closed superclass of $\mathcal V$ contains the entire family $\mathcal S$ from Section 6.1. If this superclass has a finite forbidden list, Proposition 3 gives unbounded clique-width. In particular *every* finite list of connected obstructions admitting $\mathcal V$ has unbounded-width models, since such a list defines a disjoint-union-closed class. Self-complementarity gives the same conclusion for finite lists all of whose obstructions have connected complements.

On inputs for which Proposition 12 succeeds, a solver for connected forbidden lists would therefore decide Q47, with the original positive outputs obtained by Section 3. One may also apply the test to the complemented input. The example proves that neither choice, even allowing arbitrary bounded-width superclasses instead of the exact component closure, covers all bounded inputs. A reduction changing the graph representation would require a separate argument.

### 6.11 A uniform reduction eliminating small modules from the forbidden graphs

**Theorem 13.** Given an arbitrary Q47 input $F$ and any integer $d\ge2$, one can compute an ordinary finite forbidden list $D$ with $B(D)\iff B(F)$. Every member of $D$ has order greater than $d$ and has no module of size between two and $d$ inclusive. A module is a set of vertices such that each outside vertex sees either all or none of the set. In particular recognition remains as hard as unrestricted Q47 when all forbidden graphs are required to have neither adjacent nor nonadjacent twins. This reduction preserves all original members and allows further graphs built by substitution. The prohibition on connected approximations in Section 6.10 concerns a different restriction on the forbidden graphs.

**The substitution class.** Let $\mathcal K_d$ be generated from singletons by repeatedly substituting graphs at the vertices of graphs of order at most $d$. In a substitution each vertex is replaced by a nonempty graph and adjacency between two different blocks is complete or empty according to the original pair. Include the empty graph separately. The generating operations compose, so substituting members of $\mathcal K_d$ into another member stays in $\mathcal K_d$. This hereditary class has clique-width at most $d$: finish each of at most $d$ child expressions with a distinct uniform label, take their union, and join the prescribed label pairs. With labels forgotten this constructs the required graph.

Call a graph modularly prime if its only nonempty modules are singletons and its full vertex set. Membership in $\mathcal K_d$ is equivalent to having no modularly prime induced subgraph of order greater than $d$. Indeed a prime induced graph meeting multiple substitution blocks takes at most one vertex from each. Conversely, a graph of order greater than $d$ with no such prime has a proper nonsingleton module. Contracting the module to one representative and restricting to the module both give smaller induced graphs. Induct and substitute back. This characterization supplies an effective $\mathrm{MSO}_1$ membership formula, including when the graph tested is an induced vertex set.

We need one order-theoretic fact. For each finite vertex palette, coloured $\mathcal K_d$ is well-quasi-ordered by colour-preserving induced embedding. Represent a graph by its ordered substitution tree, with a symbol for each indexed template on at most $d$ vertices and a colour at each leaf. Kruskal's tree theorem makes these finite-alphabet ranked trees well-quasi-ordered under ordered homeomorphic embedding. The corresponding graph embedding is induced: a comparison descending into a child restricts to that block, and a comparison at equal template symbols preserves the adjacency between all matched children. The symbols have fixed arities, so all child positions match at equal symbols. The result also holds for the empty graph. [Kruskal's tree theorem and labelled graph orders, Dumas and Lopez, §1 and references](https://drops.dagstuhl.de/storage/00lipics/lipics-vol380-lics2026/html/LIPIcs.LICS.2026.38/LIPIcs.LICS.2026.38.html)

**A computable bound for separating two marked vertices.** Call a pair $x,y$ good in a graph when some module containing both induces a member of $\mathcal K_d$. Allow the whole graph as that module. Goodness persists under restriction retaining the two marks. There is a computable $c_d$ such that every bad pair is already bad on a restriction of order at most $c_d$.

To prove this, start with the two marks and, while the current set induces a member of $\mathcal K_d$, add one outside vertex distinguishing two of its vertices. Such a vertex must exist, since otherwise the current set itself is a good module. Every module containing both marks in the restricted graph of selected vertices must contain each successive vertex, by induction on the distinguishing steps. Thus the first selected set outside $\mathcal K_d$ already witnesses badness. In an induced-minimal bad marked graph this is the entire graph, and omitting its last vertex leaves a member of $\mathcal K_d$. The last vertex is distinct from both marks because every two-vertex graph belongs to $\mathcal K_d$.

These minimal bad marked graphs form a finite family up to marked isomorphism. Otherwise, delete the last vertex of each as just described and colour the remaining vertices by their mark status and adjacency to the deleted vertex. Two of the resulting graphs are comparable by the labelled well-quasi-order above. Extending the embedding by matching the deleted vertices contradicts induced minimality of the larger marked graph. For effectivity, every minimal bad host has rank-width at most $d+1$ by Section 2, hence clique-width at most $2^{d+2}-1$. For $n=2,3,\ldots$ test at that label budget for a graph of order greater than $n$ with two distinct vertices forming a bad pair that becomes good upon each deletion of an unmarked vertex. This is an $\mathrm{MSO}_1$ sentence using the membership formula above. The fixed-budget automaton decides its emptiness. Every minimal host is covered, so the first empty test gives $c_d$. Finiteness proves termination. This step supplies a bound that can be found from $d$ alone.

**Computing the new list.** Call a module a $\mathcal K_d$-module if its graph belongs to $\mathcal K_d$. The inclusion-maximal nonempty such modules partition any nonempty graph. Singletons cover it. For two intersecting modules their union is a module, since an outside vertex agrees on both via any common vertex. Their union is still in $\mathcal K_d$: any prime induced graph on more than $d$ vertices in the union would lie in neither module, hence meet each in at most one vertex, an impossibility. The quotient $Q$ by these maximal modules is an induced graph on one representative per block.

Let $\mathcal D$ consist of the substitutions of $\mathcal K_d$ graphs into members of $\mathcal C_F$, with the empty graph included whenever permitted. This class is hereditary. A nonempty graph belongs exactly when its quotient $Q$ belongs to $\mathcal C_F$. Necessity follows because the blocks of any proposed substitution refine the maximal modules, so one representative per maximal module gives an induced subgraph of the proposed outer graph. Sufficiency follows by substituting the maximal modules themselves. Membership on a finite graph is thus decidable by enumerating modules.

If $Q$ contains a forbidden copy of order $h$, choose one representative from each of its $h$ blocks. Every pair of representatives is bad in the original graph. For each pair retain at most $c_d$ vertices witnessing this, and take their union together with the representatives. The pairs stay bad on the union by persistence of goodness under restriction. Hence the representatives still lie in distinct maximal modules of the restricted graph, and its quotient still contains that forbidden copy. With $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$, enumerate graphs up to order $m+c_d\binom{m}{2}$ and output the induced-minimal ones outside $\mathcal D$. This finite ordinary list $D$ defines exactly $\mathcal D$. The pair-witness argument is related to the use of minimal blocks in products of permutation classes. [Brignall, *Wreath products of permutation classes*](https://www.rbrignall.org.uk/papers/wreath-product.pdf)

When $\mathcal C_F$ contains a singleton, $\mathcal D$ contains $\mathcal K_d$, hence every graph of order at most $d$. Furthermore a minimal forbidden graph cannot have a proper nonsingleton $\mathcal K_d$-module. Contracting it to one representative gives a proper induced graph in $\mathcal D$, and substituting the module back preserves $\mathcal D$ by substitution closure of the inner class. This proves the stated restriction, including the case of both types of twins. Width boundedness is preserved in both directions: $\mathcal C_F\subseteq\mathcal D$, and a $k$-expression for any outer graph becomes a $\max(k,d)$-expression for the substitution by replacing each leaf with the inner expression finished uniformly in the leaf's label. Thus the compiled list gives the same Q47 decision. If $\mathcal C_F$ lacks a singleton, the original input is trivially bounded. For the decision reduction first replace that input by $\{K_2,\overline{K_2}\}$, whose class consists of the empty graph and a singleton. The same construction then returns a normalized list defining $\mathcal K_d$. The original degenerate grammar is given in Section 4. ∎

The result holds for each supplied $d$, including $d$ chosen from the input size. Requiring every obstruction to be modularly prime would be a further restriction: the proof permits an obstruction to contain a proper module whose graph lies outside $\mathcal K_d$. In particular its analysis does not yield a solver for the normalized inputs.

There is a sharp difference if one tries to make the *rank-width* of every forbidden graph large. Every finite list consisting solely of graphs of rank-width greater than one defines an unbounded-width class. Every forest has rank-width at most one: when attaching a pendant vertex to $v$, subdivide the edge incident to the leaf for $v$ in the decomposition and attach the new leaf there. At cuts keeping the two vertices together the new adjacency row or column across the cut is zero, and the singleton cuts have rank at most one. The cases of at most two vertices and disjoint unions follow directly. Hence such a list misses all of $\mathcal S$, and Proposition 3 applies. In particular the modular restriction in Theorem 13 can be increased arbitrarily while retaining both Q47 outcomes, whereas imposing this rank-width restriction leaves only the negative outcome.

### 6.12 Deciding boundedness for finite samples on a cycle of ordered parts

Fix $q\ge3$ parts indexed cyclically, each a copy of $\mathbb R$. In each part choose clique or independent set, and for each pair of nonconsecutive parts choose complete or empty adjacency. On link $i\to i+1$ choose a sign $<$ or $>$ and an arbitrary increasing bijection $f_i:\mathbb R\to\mathbb R$. The points $x$ in part $i$ and $y$ in part $i+1$ are adjacent precisely when $y$ bears the chosen relation to $f_i(x)$. Take finite samples with distinct points in each part and no equality in any comparison. Let $\mathcal L$ consist of all resulting unlabelled graphs as the samples and bijections vary, with $q$ and the bits fixed.

**Theorem 14.** Given the bits, $q$ and a finite ordinary forbidden list $F$, bounded clique-width of $\mathcal L\cap\mathcal C_F$ is decidable. Exactly two membership tests per forbidden graph suffice. A positive answer gives an effective budget, exact grammar and parser for the intersection. In particular the decision covers samples that avoid $F$ even when their ambient layout contains a forbidden graph.

**The two tests.** Set all maps to the identity except the closing map $q-1\to0$, which is translation by $e$. Denote the class of finite samples of this layout by $A_e$, for $e=+1,-1$. For each $e$, test whether some $H\in F$ belongs to $A_e$. The intersection has bounded width exactly when both signs give a hit.

To test a graph on $h$ vertices, enumerate its assignments to parts. Check all uniform adjacencies. On the active links each edge and each nonedge specifies a strict difference inequality $x_v-x_u<b$ with integral $b$. Replace it by $z_v-z_u\le(h+1)b-1$. This system is feasible precisely when there is no negative directed cycle, decidable by shortest paths. Indeed every simple cycle of the strict system must have integral weight at least one, and subtracting its length after scaling preserves nonnegativity in exactly this case. Conversely a solution of the scaled inequalities divided by $h+1$ solves the strict system. A small perturbation makes the points distinct within each part. The empty assignment works for the empty forbidden graph.

**Why these two tests suffice.** Use the increasing coordinate changes obtained by transporting the coordinate of part zero along the first $q-1$ links. In these coordinates those links are identities, and the closing map is $T=f_{q-1}\circ\cdots\circ f_0$. Partition the real line into single fixed points of $T$ and the open interval components of the complement of its fixed set. These blocks are ordered and invariant. Within any open block where $T(x)>x$, the iterates $T^n(x)$ increase to the right endpoint as $n\to+\infty$ and tend to the left endpoint as $n\to-\infty$. An interior limit would be fixed by continuity. Send $[x,T(x)]$ increasingly onto $[0,1]$ and extend by the iterates. This conjugates $T$ to translation by one. Applying the construction to $T^{-1}$ handles $T(x)<x$. Every block therefore gives a sample of $A_{+1}$ or $A_{-1}$, or has at most $q$ vertices. Between two blocks adjacency depends only on their order and the two parts of the endpoints.

Both $A_e$ are minimal hereditary classes of unbounded clique-width. To see this, reversing all coordinates handles $e=-1$ by reversing the link signs. For $e=+1$ translate a finite sample off integral coordinates and write its points as $k+s$ with $k\in\mathbb Z$ and $0<s<1$. Put the point from part $i$ in column $qk+i$, ordered within columns by $s$. The only comparisons depending on $s$ occur between consecutive columns. The closing link has this property because it compares the last part in integer block $k$ with the first in block $k+1$. Each link between consecutive columns is a half-graph. Each column is complete or empty internally. Between columns at distance greater than one the bond is determined by the two ordered residues modulo $q$. For the two directions of a nonclosing link this follows by comparing integer parts whenever the columns are nonconsecutive. On the closing link the same comparison uses $k+1$ on the last-part side.

This is precisely the finite age of an array in Section 6.2. Perturb the fractions of a finite sample to be distinct and use their ranks as rows. In the opposite direction, for a finite set of discrete array entries use one common fraction per row and then perturb it slightly downwards as the column increases within that row. This realizes the weak row comparison “left at least right” by a strict comparison and simultaneously preserves its complement. A shift by a multiple of $q$ puts any finite interval of columns on the positive half-line. All links have type 2 or 3, so the class has unbounded width. The full array is periodic, and the number of distinct bond neighbourhoods from a prefix into the remaining suffix is at most $q+1$. Indeed all prefix columns except the last see that suffix solely by ordered residues. These are the hypotheses for minimality in the array theorem. [Brignall and Cocks, Corollary 3.12, §4.1 and Theorem 4.10](https://www.rbrignall.org.uk/papers/cw-framework.pdf)

If one test has no hit then its whole prototype is permitted. If both have hits, each $A_e\cap\mathcal C_F$ is a proper hereditary subclass of $A_e$, hence has bounded width. Every occupied block in any permitted sample now has a common budget $k$ (increase it to cover $q$ vertices). Refine the labels of a block expression by their part: each join is implemented for all corresponding pairs of refined labels and each relabelling preserves the part. At the end collapse the labels to one per part. Append occupied blocks in order, adding the specified edges between separate old and new part labels and merging the new labels into the old ones. This uses at most $qk+2q$ labels regardless of the number or choice of blocks. This proves the criterion.

For effectivity of the positive outputs, the condition defining $\mathcal L$ is existential monadic second order. Guess the $q$ parts and check the uniform bits. Within each part compare two vertices by inclusion of their neighbourhoods in each incident part, reversing inclusion when the neighbourhood must shrink with increasing coordinate. For the outgoing link the neighbourhood grows for $<$ and shrinks for $>$, and for the incoming link these directions are interchanged. Require the intersection of the two resulting relations to compare every pair. These first-order checks are necessary. For sufficiency, the intersection is transitive and reflexive by inclusion. Linearly order each part by its total preorder, breaking ties arbitrarily. Every source vertex now sees an initial or final segment of the ordered target part, with the cut positions nondecreasing in source order. Give the points in each part increasing real coordinates. In the gaps between successive target points (including the two unbounded gaps), choose strictly increasing images for the ordered sources, allowing several images in one gap. Interpolate increasingly and extend over the two tails to obtain each required bijection. Empty parts impose no additional restriction. Thus the sentence describes exactly $\mathcal L$. Its conjunction with avoidance of $F$ is hereditary, so the increasing-bound test of Section 2 terminates in the bounded case. Compile this sentence at the resulting budget and parse by Section 4. ∎

**Other graphs of comparisons.** Allow a fixed finite simple graph on the parts to specify which pairs have one active comparison, with constant adjacency on the remaining pairs and within parts. For a *whole* layout with fixed increasing maps, its finite samples have unbounded width if and only if some chordless cycle has nonidentity composite around it, using the inverse when an edge is traversed backwards. Indeed a shortest closed walk with nonidentity composite has no repeated internal vertex or immediate backtrack: splitting a walk at a repeated vertex gives shorter closed walks, up to conjugation of their basepoints. A chord likewise splits a cycle into two shorter ones. A chordless cycle with nonidentity composite contains a prototype by the open-block argument above, reorienting comparisons along the cycle. If all composites are identities, transport one coordinate along a spanning tree in each component. Every comparison is now between matching coordinates. Process the points in coordinate order with one permanent label per part and a temporary label for the current point. Its edges to earlier points are determined by their parts. Ties can be arbitrarily broken because equality on an active link is excluded. Different components of the comparison graph interact by constants. This constructs every sample with bounded width. Consequently the search over the two prototypes on cycles of at most $q$ parts is complete for the existence of an $F$-free *whole* layout of unbounded width using at most $q$ parts (bits unrestricted).

**Five finite inputs.** Take the five pairs from Open Problem 4.20 of the 2019 survey. Here $S_{a,b,c}$ is a tree with three arms of the given edge lengths, the diamond is $K_4$ minus one edge, and the gem is $P_4$ with one extra universal vertex. Each table entry counts bit assignments whose prototype avoids both forbidden graphs. The path uses identity maps throughout and the cycles use closing translation $+1$. Reversing coordinates ranges over all bits for the other translation. [Dąbrowski, Johnson and Paulusma, Open Problem 4.20](https://arxiv.org/pdf/1901.00335)

| Forbidden pair | 3-part cycle (64 assignments) | 4-part cycle (1,024) | 4-part path (1,024) |
|---|---:|---:|---:|
| $K_3, S_{1,2,3}$ | 0 | 0 | 0 |
| $K_3, P_1+S_{1,1,3}$ | 0 | 0 | 0 |
| diamond, $P_1+P_5$ | 0 | 0 | 0 |
| diamond, $P_1+P_2+P_3$ | 0 | 0 | 0 |
| gem, $P_2+P_3$ | 0 | 0 | 0 |

The following enumeration reproduces the counts. There is one bit per unordered pair of parts including the diagonal. On active links it selects a comparison sign and elsewhere it selects an adjacency value.

```text
for each forbidden pair F and each of C3, C4, P4 as comparison graph:
    survivors = 0
    for each bit assignment:
        hit = false
        for H in F and each map from V(H) to the parts:
            skip this map if a constant pair disagrees with adjacency in H
            for each vertex pair on an active link u -> v in part order:
                b = 1 on the closing cycle link, otherwise 0
                require x[v] - x[u] < b if its adjacency calls for "<"
                otherwise require x[u] - x[v] < -b
            if the difference inequalities for this map are feasible: hit = true
        if not hit: survivors += 1
```

Every chordless cycle of length at least five contains an induced path on four consecutive parts. On that path all maps can be straightened, so the path column rules out every longer cycle, regardless of its remaining bits. Thus none of the five inputs admits an unbounded-width whole layout of this kind, even with arbitrarily many parts in the search. For each fixed cycle size, Theorem 14 also bounds the widths of *all permitted samples* on that cycle. This does not give a width bound on arbitrary permitted graphs. In fact if the number of parts is allowed to increase with each sample, any graph can be sampled by putting one vertex in every other part of a sufficiently long cycle and selecting the constant bits between those parts.

### 6.13 An explicit grid cutoff after toggling adjacency between parts

Write $\Gamma_n$ for the ordinary $n\times n$ square grid. An induced minor model assigns a disjoint connected vertex set to each vertex of the target. Two distinct sets have an edge between them exactly when their target vertices are adjacent. Let $\mathcal P_q(F)$ contain **all** $q$-flips of members of $\mathcal C_F$, with the parts and flip table chosen afresh for each graph as in Section 6.3. There is no degree restriction on either the input or the branch sets.

**Theorem 15.** Put $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$ and define
\[
 a=\sum_{h=1}^m q^h 2^{\binom h2},\qquad
 t=(m-1)2^a+1,\qquad N=(2m+10)t .
\]
The following are equivalent and decidable from $F,q$.

1. Some graph of $\mathcal P_q(F)$ contains $\Gamma_N$ as an induced minor.
2. For every $n$, some graph of $\mathcal P_q(F)$ contains $\Gamma_n$ as an induced minor.
3. The degree-four slice $\mathcal D_{q,4}(F)$ of Section 6.3 has unbounded clique-width.

In the affirmative case **every finite graph** occurs as a vertex-minor of a permitted graph. A host and its vertex-minor operations can be found effectively for each requested target.

**From one induced minor to unbounded width.** In $\Gamma_N$ take $t$ pairwise anticomplete copies of the following theta. Put horizontal paths from $x=0$ to $x=L=2m+8$ at heights $0,3,6$, and include the two vertical paths joining their ends. The induced graph on these positions has poles at the ends of the middle row. Its shortest cycle has length $2L+6$. Translate successive copies by $L+2$ columns. For each theta keep the union of its branch sets in the given grid model. Call this coloured graph a patch, using the colours of the $q$-flip. Distinct patches are anticomplete in the flipped graph.

A patch has one of at most $2^a$ sets of connected coloured induced types of orders one through $m$. Thus $m$ patches have the same set. Choose one of them, $B$, with its partition into branch sets indexed by the theta $T$. Construct $B_n$ using the theta cover $T_n$ in Section 6.3. Replace each cover vertex by a copy of its entire branch set in $B$. For adjacent cover vertices reproduce the original bipartite adjacency of their two branch sets. Keep the original internal edges and colours, and leave all other pairs of bags anticomplete. This gives graphs of degree bounded by $\Delta(B)$: the bags adjacent to a given bag map bijectively to the corresponding neighbours in $T$. Contracting the bags gives $T_n$, whose treewidth tends to infinity.

Every connected set of at most $m$ selected vertices of $B_n$ projects isomorphically as an induced coloured graph into $B$. Indeed the visited bags are within radius $m$ of one cover vertex. Its base ball is a tree since the girth exceeds $2m+1$. Lifting the paths from its centre gives a unique copy of each bag in that ball, with precisely the prescribed edges. For an arbitrary selection of at most $m$ vertices, realize each connected component in a separate one of the $m$ original patches with the same type set. This preserves every nonedge between components as well as every colour. Applying the same flip table to $B_n$ therefore produces a permitted graph, because any forbidden copy would transfer back to the original permitted graph. This is where finite induced forbiddance enters the proof.

By the bounded degree and treewidth lower bounds, [GW] gives unbounded clique-width before the flip. The cut-rank change of at most $q$ gives unbounded clique-width after the flip. We have proved unboundedness of $\mathcal D_{q,\Delta(B)}(F)$. The universal degree bound in Section 6.3 gives (3). Conversely, (3) yields unflipped graphs of maximum degree four and unbounded treewidth, using the same cut-rank comparison. Korhonen's theorem puts arbitrarily large grids in them as induced minors. They belong to $\mathcal P_q(F)$ since the flip is an involution. This proves (3) implies (2), and (2) implies (1) by taking $n=N$. Theorem 5 decides (3). [Korhonen, *Grid Induced Minor Theorem for Graphs of Small Degree*, Theorem 1](https://arxiv.org/abs/2203.13233)

**Vertex-minor consequence.** Suppose the vertex-minor closure of the permitted class were proper. A $q$-flip is a perturbation of binary rank at most $q$ when the diagonal entries, irrelevant to the simple graph, are chosen from the flip table. The perturbation matrix factors through the $q$ colour indicators. McCarty's perturbation lemma places the vertex-minors of all these perturbed graphs in a proper vertex-minor-closed class. If the lemma is applied separately at each rank up to $q$, the finite union is still proper: the disjoint union of one excluded graph per class belongs to none. Campbell et al. prove that every proper vertex-minor-closed class excludes some square grid as an induced minor. This contradicts (2). Given a finite target, enumerate permitted hosts and their finite local-equivalence orbits on vertex subsets until a sequence realizes the target. Universality proves termination. [McCarty, *Local Structure for Vertex-Minors*, Lemma 1.6.7](https://dspacemainprd01.lib.uwaterloo.ca/server/api/core/bitstreams/a3790341-2224-4c60-b8a6-34dc44a88c07/content) · [Campbell et al., *Treewidth, Hadwiger Number, and Induced Minors*, Theorem 22](https://arxiv.org/pdf/2410.19295) ∎

**Reduction for arbitrary lists.** It suffices to solve Q47 under the joint promise that $\mathcal C_F$ is monadically dependent and that for **every** $q\ge1$, every $q$-flip of every permitted graph excludes the *specified* $\Gamma_{N(m,q)}$ as an induced minor. Run the tests of Theorem 15 for successive $q$, the independence search of Proposition 6, the positive synthesis search and the proposed promise solver concurrently. Accept only upon positive synthesis. Reject upon a grid hit, an independence certificate or rejection by the promise solver. Every bounded input satisfies both promises. Every unbounded input failing either promise eventually yields a certificate, whether or not the promise solver behaves correctly on it. This reduction does not require deciding the universal promise. In particular, on the promised inputs the treewidth of every fixed-$q$ flip class is bounded by a function of its complete-minor size, by Campbell et al., Theorem 2.

Both outcomes occur under the joint promise. Cographs give the bounded outcome. For an unbounded one take the seven forbidden induced graphs of the split permutation graphs from Atminas et al., Lemma 2.1. This class has unbounded clique-width. A permutation representation is an intersection diagram of chords between two boundary arcs, so these are circle graphs. Their vertex-minor closure is proper because circle graphs form a proper vertex-minor-closed class. The vertex-minor consequence above therefore verifies the grid-exclusion promise at every $q$. For dependence, any representing permutation avoids the pattern $2143$: its four corresponding vertices would induce $2K_2$, forbidden in a split graph. Taking the inversion graph is a first-order interpretation in two linear orders. Proper permutation classes and their first-order transductions have bounded twin-width, and bounded twin-width implies monadic dependence. This supplies a finite ordinary input on which every grid test fails even though no assembly budget suffices. [Atminas et al., Lemma 2.1 and Theorem 1.1](https://www.rbrignall.org.uk/papers/bichain-min.pdf) · [Oum, *Vertex-minors of graphs*, §2](https://dimag.ibs.re.kr/home/sangil/wp-content/uploads/sites/2/2024/03/2023vertexminors-survey-revised.pdf) · [*Twin-width and permutations*, introduction](https://arxiv.org/pdf/2102.06880) · [*Twin-width VIII*, §1](https://arxiv.org/abs/2204.00722)

**The converse about vertex-minors fails on a finite list.** Forbid $2K_2,C_4,C_5$, and all graphs on at most nine vertices containing three pairwise nonadjacent vertices with pairwise incomparable open neighbourhoods under inclusion. Call the list $E$. The first three obstructions enforce a split partition $K\cup I$ into a clique and an independent set. Incomparability of three neighbourhoods is witnessed by the three vertices and at most six more, one for each failed directed inclusion. Thus the test on nine vertices applies to graphs of every order. [Földes and Hammer, Theorem 1](https://doi.org/10.4153/CJM-1977-069-1)

In every permitted graph, the neighbourhoods of vertices in $I$, ordered by inclusion and with repeats identified, have width at most two. By Dilworth's theorem split $I$ into two neighbourhood chains. This gives three parts whose internal adjacencies are constant and between each pair of which the bipartite graph is a chain graph (one side's neighbourhoods are nested). After a $q$-flip, refine the three parts by the colours to get at most $b=3q$ parts of the same kind. Bipartite complementation reverses inclusion, preserving the chain property. If the resulting graph has maximum degree $d$, at most $d$ vertices on each side of each pair have any cross edge: on the opposite side a largest neighbourhood contains all of them. A clique part with an internal edge has at most $d+1$ vertices. There are at most $b(d+1)+2d\binom b2$ nonisolated vertices in total. Thus all bounded-degree slices before flipping back have bounded clique-width for fixed $q,d$, and the cut-rank inequality preserves boundedness after flipping back. By Theorem 15, $E$ fails the grid test at **every** $q$.

Nevertheless, given *any* bipartite graph $J$ with indexed sides of sizes $r,s$, construct a permitted vertex-minor host for its one-subdivision. Use independent point intervals at $-1,\ldots,-r$, $1,\ldots,s$, and $0$. The remaining intervals all contain zero and form a clique. For each $i$ include $[-i,0]$, for each $j$ include $[0,j]$, and for each edge $ij$ of $J$ include $[-i,j]$, keeping each interval as a separate vertex. All edges are interval intersections. The point intervals on each side of zero form a neighbourhood chain, and the zero point sees the whole clique. Any independent triple containing a clique vertex and two point vertices has each of those points' neighbourhoods contained in the clique vertex's neighbourhood (neither point sees that vertex). Thus this split graph avoids $E$.

Locally complement at the zero point and delete it, leaving a bipartite graph. Regard the other point vertices as a row basis over $\mathbb F_2$ and each interval vertex as its neighbourhood column. The auxiliary intervals $[-i,0]$ and $[0,j]$ give two disjoint blocks of nonempty prefix vectors. Together these are a basis: successive differences in each block are the coordinate units. The column for $[-i,j]$ is the sum of the two auxiliary columns indexed by $i,j$. Exchange the row basis for the prefix basis by edge pivots. To verify this operation directly, pivot on an edge from basis vertex $x$ to column $y$ by locally complementing at $x,y,x$ in order. The endpoints exchange their other neighbours. For each remaining column $z$ containing $x$, the coordinates outside $x$ are toggled at precisely the other neighbours of $y$, and its new coordinate on basis vertex $y$ is one. Columns missing $x$ keep their coordinates and have new coordinate zero. This is exactly substitution for $x$ in the vector $y$. Process the prefixes in order of increasing length within each block, replacing the unit for the new last position each time. It has coefficient one since the shorter prefixes vanish at that position. Delete the old units. The remaining edge columns have just their two endpoint auxiliaries as neighbours, giving the one-subdivision of $J$.

For an arbitrary simple graph $H$, take $J$ to be the one-subdivision of $H$. The construction gives a length-four path per edge of $H$. Successively locally complement and delete its internal degree-two vertices to recover that edge, with no other pair changed. Isolated vertices survive as auxiliaries. Hence $\mathcal C_E$ has all graphs as vertex-minors. In particular, testing all fixed group counts and all induced grid sizes would miss this form of universality. This example also distinguishes the two promises in the reduction. Colour the two sides of point vertices, the two auxiliary interval families, and the edge intervals by their roles. On either point side, reverse inclusion of the neighbourhoods in its auxiliary family orders the points by distance from zero: every two distinct indices are distinguished by the shorter prefix. A first-order formula now identifies, for each edge interval, its farthest adjacent point on each side. Joining those two endpoints interprets $J$. With $J$ the one-subdivision of $H$, two distinct negative points are adjacent in $H$ precisely when they have a common positive neighbour in $J$. This fixed transduction yields every $H$, proving monadic independence despite all the grid exclusions. Conversely, the subcubic input of Section 5.2 is monadically dependent and fails the grid exclusion with the identity flip by Korhonen’s theorem. The split permutation input above shows that unbounded width can also occur when both promises hold.

### 6.14 When an ordered-pattern problem gives an actual finite graph list

For a permutation $\pi$, let $I(\pi)$ be its inversion graph. Two entries are adjacent when their position and value orders disagree. Let $J(\pi)$ have the same vertices, with an edge between consecutive entries in either order. Write $\mathcal P$ for the finite permutation graphs, i.e. the graphs isomorphic to some $I(\pi)$. A linear forest is a disjoint union of paths, allowing isolated vertices and the empty graph.

**Theorem 16.** Given any finite ordinary list $F$, the slice $\mathcal C_F\cap\mathcal P$ admits a finite ordinary forbidden list **if and only if** $F$ contains a linear forest and the complement of a linear forest. The two witnesses may coincide. On success one can output such a list, with the additional obstructions of order at most $2m+10$, where $m$ is the largest input order or one, whichever is greater. It is also decidable whether $\mathcal C_F\subseteq\mathcal P$.

For any $F$, form the finite permutation list $D_F$ by enumerating, for each $H\in F$, all permutations of length $|V(H)|$ with inversion graph isomorphic to $H$. Then
\[
 \mathcal C_F\cap\mathcal P \text{ has bounded clique-width}
 \quad\Longleftrightarrow\quad
 \{J(\pi):\pi\text{ avoids }D_F\}\text{ has bounded treewidth}.
\]
There is also a test in the reverse direction. Given any finite list $D$ of forbidden permutations, put $E=\{I(\delta):\delta\in D\}$. There is a finite ordinary list $L$ for which **all** permitted graphs are permutation graphs and **every** permutation $\pi$ satisfies
\[
 I(\pi)\in\mathcal C_L\quad\Longleftrightarrow\quad\pi\text{ avoids }D
\]
if and only if both of the following finite tests pass.

1. Every permutation in $D_E$ contains some member of $D$ as a pattern.
2. $E$ contains a linear forest and the complement of a linear forest.

On success the construction for $F=E$ outputs $L$. Q47 on this actual list is exactly the bounded-treewidth question for the specified permutations. The representation requirement here quantifies over all realisers of a graph.

**Why the graph list exists.** Every linear forest occurs in a path, and every path is a permutation graph. For the latter fact one explicit construction takes the first $2k$ terms of $4,1,6,3,8,5,\ldots,2k+2,2k-1$ and standardises them. The entry in position $2i-1$ is adjacent precisely to the entries in positions $2i$ and, when present, $2i+2$. This gives a path on $2k$ vertices; take an induced subpath for odd orders. Complementing permutation graphs is achieved by reversing one order.

Suppose $F$ contains no linear forest. All linear forests belong to the slice. If a finite list defined that slice, choose an odd cycle whose order is at least five and exceeds every order in the list. It is outside $\mathcal P$: an inversion graph has a transitive orientation by position order, whereas a chordless odd cycle of length at least five would have to alternate sources and sinks. Every proper induced subgraph of the cycle is a linear forest, so none of the listed obstructions could occur. Complementation gives the second necessary condition. The same large cycles exhibit failure of $\mathcal C_F\subseteq\mathcal P$ whenever the corresponding forest test fails, by choosing their order larger than $m$.

For sufficiency take $t=2m$. A linear forest on at most $m$ vertices fits in $P_t$ by leaving one unused vertex between components. Thus the two forest witnesses exclude $P_t$ and its complement in $\mathcal C_F$. Gallai's list for comparability graphs, together with its complements, detects all nonpermutation graphs: a finite graph is a permutation graph precisely when it and its complement admit transitive orientations. For the reverse implication in this characterisation, take the union of the two orientations, then take their union with the first orientation reversed. Each union is a tournament with no directed triangle, since two edges of any directed triangle would belong to the same transitive orientation and force its third edge. Their two total orders disagree exactly on the original graph edges.

Here is the size bound used from Gallai's list. In the numbering of Figure 4 of Kenkireth, Sajith and Sasidharan, the eleven individual graphs have at most ten vertices. In the first four indexed families the perimeter contains an induced path after omitting the hub vertices, pendant or exceptional vertices, and, for the plain cycle, one cycle vertex. In families 2–4 one can take the consecutive perimeter indices from 2 through $2n-1$. Families 5 and 6 are complements of cycles. In families 7–9 the numbered vertices $1,\ldots,n$ induce the complement of a path, with at most five other vertices. In particular every listed graph of order greater than $t+10$, or its complement, contains $P_t$ or its complement. This use of the list only concerns the displayed induced paths. [Gallai, *Transitiv orientierbare Graphen*](https://doi.org/10.1007/BF02020961) · [Kenkireth, Sajith and Sasidharan, §2.2, Remark 1 and Figure 4](https://arxiv.org/pdf/2502.06979) · [Oudrar, Pouzet and Zaguia, argument preceding Theorem 80](https://arxiv.org/pdf/2206.01557)

Append to $F$ every nonpermutation graph on at most $t+10$ vertices, testing finite graphs by enumerating orders. If a graph avoiding this output were outside $\mathcal P$, Gallai's characterisation would give it a listed induced obstruction. A small one is expressly forbidden; a larger one contradicts the two path exclusions. The output therefore defines exactly the slice. To decide whether the original class is already contained in $\mathcal P$, test whether each additional obstruction contains an original forbidden graph. This also produces a permitted nonpermutation graph on failure of this last test.

**Width and the loss of order information.** Restricting to entries of a permutation and then standardising has precisely the effect of taking an induced subgraph of its inversion graph. Consequently avoidance of $D_F$ is equivalent to avoidance of $F$ by the inversion graph, including for the empty permutation. Put the entries in position order on one boundary arc of a circle and in *reverse* value order on the other, and match equal entries by chords. The crossing graph is $I(\pi)$. In the graph of chord endpoints, take the cycle around the boundary and add the chord matching. Contracting the matching gives $J(\pi)$ with at most two additional edges. Conversely double each entry in every bag of a decomposition of $J(\pi)$, using one copy for each endpoint. This covers the chords and both boundary paths. Adding one endpoint of each of the two connecting boundary edges to all bags covers those edges. Thus the endpoint graph has treewidth at most $2\operatorname{tw}(J(\pi))+3$, and $J(\pi)$ is a minor of it. Courcelle's Theorem 15 relates treewidth of the chord endpoint graph to clique-width of the crossing graph in both directions. [Courcelle, *Circle graphs and monadic second-order logic*, Theorem 15](https://www.labri.fr/perso/courcell/Textes/CircleGraphsFinalVersion.pdf)

One may apply the theorem only to connected crossing graphs. Each connected component of $I(\pi)$ is an interval in both orders: any point between the ends of an inversion in one order must invert with at least one end, and the spans of the edges of a connected component cover its span. Distinct components occur in the same sequence in both orders. To combine decompositions of their $J$ graphs, add the first and last points in both orders to every bag of the corresponding component. Connect successive decompositions by a bag containing their at most eight boundary points. This covers every edge between components. Conversely each component's $J$ is an induced subgraph of the full $J$, and disjoint union preserves a clique-width bound. Singletons and the empty permutation affect neither boundedness claim.

Finally, if test 1 fails, an allowed permutation and a forbidden permutation have isomorphic inversion graphs: take the witness in $D_E$ and the member of $D$ with that same graph. No unlabelled graph condition can make the indicated decisions on them. If test 1 passes, avoidance of $D_E$ and of $D$ coincide: $D\subseteq D_E$, and an occurrence from $D_E$ contains one from $D$. Hence the required output class is exactly $\mathcal C_E\cap\mathcal P$. The first part of the theorem supplies the necessary and sufficient second test and the actual finite output. ∎

**Controls on the reduction.** For $D=\{2413,3142\}$ both graphs are $P_4$, and those are the only two permutations representing $P_4$. The resulting class is the cograph control of Section 5.1. For $D=\{231\}$, the permutation $312$ witnesses failure of the first test. For $D=\{321\}$ the first test passes since the only representation of $K_3$ is $321$, and the linear-forest test fails. Its allowed inversion graphs include every path. Thus even exact preservation of the pattern decision under change of realiser does not suffice for a finite graph list.

A bounded answer on the permutation slice alone cannot decide unrestricted Q47. On the maximum-degree-three input of Section 5.2 the slice even admits linear expressions with five labels. Process the points in position order. At any cut, every earlier point adjacent to some later point is adjacent to the later point of least value. There are at most three such earlier vertices. Give each its own label, use one permanent label for earlier vertices with no future neighbour, and use the fifth to create the next point. Join it to the required individual labels, move vertices with no remaining future neighbour to the permanent label, and recycle the available individual labels. Section 5.2 gives unbounded width on the same input for unrestricted graphs. In the other direction, unbounded treewidth of the avoiding permutations always certifies failure for the original list.

### 6.15 A restriction on the forbidden graphs in any undecidability reduction

Let $\mathcal K_d$ be the substitution class of Section 6.11, for $d\ge2$. The template bound applies to the **forbidden graphs themselves**. The number of forbidden graphs, their orders, and the permitted graphs are unrestricted. One may apply the restriction after discarding redundant forbiddances by induced-subgraph tests.

**Theorem 17.** For each fixed $d$, there exists a finite table of ordinary finite lists $E_1,\ldots,E_s\subseteq\mathcal K_d$ such that for every finite $F\subseteq\mathcal K_d$,
\[
 \neg B(F)\quad\Longleftrightarrow\quad
 \exists i\ \forall H\in F\ \exists J\in E_i\quad J\subseteq_{\rm ind}H.
\]
Thus no computable undecidability reduction for Q47 can have all its irredundant forbidden graphs in one fixed $\mathcal K_d$. This is a nonuniform decision result: it proves existence of a deciding program for each fixed domain. It does not compute the table from $d$.

There is a uniform conclusion at each **specified** rank threshold. From $d,r$ one can compute the *least* order $n(d,r)$ such that for every finite $F\subseteq\mathcal K_d$, if some permitted graph has rank-width greater than $r$, then some permitted graph on at most $n(d,r)$ vertices does. In particular the same finite collection of test graphs works regardless of the number or order of the forbiddances in this domain.

**Proof of the finite table.** For finite lists write $E\preceq F$ if every member of $F$ contains an induced member of $E$. This is precisely $\mathcal C_E\subseteq\mathcal C_F$: sufficiency is transitivity of containment, and necessity follows by testing each $H\in F$ in $\mathcal C_E$. Thus failure of a uniform width bound is upward closed under $\preceq$.

Use the better-quasi-order theorem for finite ordered rooted trees with a finite alphabet of vertex labels under label-preserving homeomorphic embedding respecting the order of the branches. Its needed consequence is the following pair-array property: for any choice of one such tree $T_{ij}$ for each $i<j$ in $\mathbb N$, there exist $i<j<k$ with $T_{ij}$ embedding in $T_{jk}$. This is the better-quasi-order test on the barrier of two-element sets. In the substitution trees of Section 6.11 the node label gives the entire indexed template and its arity. At a matched internal node, equality of arities and preservation of branch order force the $a$th child to map into the $a$th branch, for every $a$. Two selected leaves therefore have the same adjacency as their images, read from the template at their least common ancestor. A one-node label handles the empty graph separately. Choosing one representation of each graph transfers the pair-array property to $\mathcal K_d$ under induced embeddings. [Pouzet and Sobrani, *The order type of the collection of finite series-parallel posets*, discussion of labelled structured trees](https://www.academia.edu/20764273/The_order_type_of_the_collection_of_finite_series_parallel_posets) · [McKay, *Better-Quasi-Orders*, §§2.1 and 2.4](https://ueaeprints.uea.ac.uk/id/eprint/56893/1/Thesis_Gregory_McKay.pdf)

Suppose a sequence of lists $F_i$ has no $i<j$ with $F_i\preceq F_j$. For each $i<j$ choose $H_{ij}\in F_j$ containing no induced member of $F_i$. For $i<j<k$, $H_{ij}$ belongs to $F_j$ and hence cannot embed in $H_{jk}$. This contradicts the pair-array property. Consequently the lists are well-quasi-ordered in exactly the direction required, including when their lengths grow. Every upward-closed subset has a finite generating subset: otherwise pick each successive member outside the upward closure of all previous picks, giving a forbidden bad sequence. Apply this to $\neg B$ to obtain the table. Comparing two finite lists is decidable. A program with that finite table built in decides recognition, and Section 3 supplies the required outputs on its positive branch. Composing such a program with a purported computable reduction from an undecidable predicate would decide that predicate; the contradiction only needs existence of the finite program.

**Computing the threshold test graphs.** Apply the same argument to the upward-closed property that $\mathcal C_F$ contains a graph of rank-width greater than $r$. For each of its finitely many generating lists pick one such permitted graph. The maximum of their orders is a sufficient cutoff, since a graph permitted by a generating list is permitted by every list above it. This proves existence before making any effectivity assumption about those generators.

For $N=0,1,\ldots$, enumerate every subset $A$ of the finite collection of graphs in $\mathcal K_d$ on at most $N$ vertices, up to isomorphism. Membership in $\mathcal K_d$ is decidable by Section 6.11. Test by exhaustive enumeration whether all $A$-permitted graphs on at most $N$ vertices have rank-width at most $r$. If this holds, use Theorem 2 to test whether it holds at all orders. A list passing the small test and failing the global test disproves this $N$. If no such list occurs, return $N$. Indeed, for any counterexample list $F$ of arbitrary orders retain just its members of order at most $N$ as $A$. The restrictions on graphs through order $N$ are identical, and any global witness for $F$ remains a witness for $A$. Conversely each enumerated $A$ is an admissible input in its own right. This proves correctness, leastness, and termination. The proof applies verbatim to any decidable domain of forbidden graphs with the pair-array property.

**Rank one and the need for the template hypothesis.** For $d\ge5$ the exact cutoff is $n(d,1)=d+1$. Rank-width at most one is characterised by exclusion of the house, gem, domino, and all chordless cycles $C_j$ for $j\ge5$. The first three graphs have at most six vertices. A chordless cycle of order $s\ge5$ is modularly prime: a proper nonsingleton module would have an outside vertex adjacent to it by connectedness, making the module exactly the two neighbours of that vertex. Their other neighbours distinguish them. Thus $C_{d+1}\notin\mathcal K_d$. If a permitted $C_j$ has $j>d+1$, then $C_{d+1}$ is permitted too: every proper induced subgraph of $C_{d+1}$ occurs in $P_d$, hence in $C_j$, and the whole cycle is ineligible as a forbiddance. This proves the upper bound. For the lower bound forbid every graph through order $d$ of rank-width greater than one. All are in $\mathcal K_d$, while $C_{d+1}$ is permitted since all its proper induced subgraphs are linear forests of rank-width at most one. [Oum, *Rank-width and vertex-minors*](https://mathsci.kaist.ac.kr/~sangil/pdf/vminor1.pdf) · [Kwon, Theorem 5.1](https://mathsci.kaist.ac.kr/~ojkwon/ojoungthesis.pdf)

In contrast, even a bound of **two** on the rank-width of every forbidden graph gives no uniform order cutoff at $r=1$. For each $N\ge6$ forbid the house, gem, domino and $C_5,\ldots,C_N$. Each has rank-width two by induced minimality and the one-vertex inequality in Section 2. Every permitted graph of order at most $N$ has rank-width at most one, and $C_{N+1}$ witnesses failure. Nor can one stop the positive synthesis search at a rank depending only on $d$: the cograph lists $\{K_t,\overline{K_t}\}$ define finite classes by Ramsey, and as $t$ grows these classes admit every finite graph. The fixed-threshold cutoff therefore does not supply the missing cutoff for the search over ranks. ∎

### 6.16 Deciding the coloured bipartite source problem through order three

**Theorem 18.** In the input language of Theorem 9, if every forbidden pattern has at most three vertices, bounded clique-width is decidable uniformly in both palettes and the entire list. Thus a computable undecidability reduction through that compiler must use irredundant source patterns with at least four vertices on some inputs. There is no restriction here on the size of the ordinary graphs output by the compiler.

**A component selection lemma, valid at every pattern size.** Suppose the underlying graphs of a class defined by a finite coloured induced-forbidden list $P$ exclude $K_{t,t}$ as a subgraph. The ambient language can be all coloured graphs or coloured bipartite graphs with specified sides. Assume every member of $P$ is nonempty. Form a finite family of lists $D$ by choosing one connected component of each forbidden pattern, retaining its colours. Write $\mathcal A_D$ for avoidance of the chosen components in the same ambient language. Every $\mathcal A_D$ is a subclass of $\mathcal A_P$. There is a computable $b=b(P,t)$ such that **every** $G\in\mathcal A_P$ has a set of at most $b$ vertices whose deletion puts it in one of the $\mathcal A_D$. Consequently $\mathcal A_P$ has bounded width exactly when every $\mathcal A_D$ does, by the one-vertex rank-width inequality of Section 2. The selected list may depend on $G$.

To prove the deletion bound, fix one forbidden graph $H$ of order $m$ with components $H_1,\ldots,H_h$, counting repetitions. Take $L$ to be a finite multicolour Ramsey number guaranteeing either $h$ indices with all pairs of colour zero, or $2t$ indices with all pairs of a common nonzero colour, for $m^2$ nonzero colours. Suppose each $H_j$ has at least $mL+1$ vertex-disjoint induced coloured copies in $G$. Assemble $L$ disjoint groups, each containing a copy of each $H_j$, by greedy choice. At each choice at most $mL$ previously used vertices obstruct at most $mL$ members of the current disjoint packing. Each group has $m$ vertices in fixed positions. Colour an ordered-index pair of groups zero when they are anticomplete. Otherwise colour it by the positions of the ends of a chosen edge, first position in the earlier group. A homogeneous nonzero set of size $2t$ would give $K_{t,t}$ using the first position from the first $t$ groups and the second position from the last $t$ groups. A homogeneous zero set of size $h$ would give an induced $H$ by taking component $j$ from group $j$. Both are impossible. Thus one $H_j$ has packing number at most $mL$. The vertices of a maximal disjoint packing of that component meet every occurrence and number at most $m^2L$. Do this independently for each $H$ in the original graph and delete the union of those vertex sets. Induced deletion cannot introduce any chosen component. Summing the bounds gives $b$ and proves the lemma, including the empty-list case.

**Putting the three-vertex input in the scope of the lemma.** A forbidden empty pattern gives the empty class immediately. If a pattern uses just one colour, that colour occurs at most twice in a permitted graph, since its vertices lie on one side and are independent. Erase all such colours and restrict the input to patterns wholly on the surviving palette. Each permitted graph loses at most twice the original palette size, and every permitted graph on the smaller palette was originally permitted. This preserves boundedness. If one side is now empty the remaining graphs are edgeless. For each surviving row colour $a$ and column colour $c$, look for a forbidden pattern supported on exactly those two colours. If some pair has none, all bipartite graphs using just that pair are permitted, including subcubic walls. This gives a negative answer.

Otherwise choose one such pattern for each pair. On two vertices it forces all cross pairs to be edges or all to be nonedges. On three vertices there is a distinguished vertex on its own side. Forbidding the pattern forces each vertex on that side to have at most one neighbour of the opposite colour, at most one nonneighbour of that colour, or a constant adjacency bit toward that entire colour. These are precisely the exclusions of entries $11$, $00$, and $01$ up to interchanging the two same-colour vertices. In the constant-bit case refine the distinguished colour by one bit per such pair to record that vertex's value. Over an empty opposite colour either value works. The finite refined palette represents exactly the original graphs when the bits are constrained: take all refined lifts of the original forbidden patterns and forbid each two-vertex discrepancy with a prescribed bit. Every permitted original colouring lifts, and every permitted refinement projects to one.

Choose a single flip table on the refined row and column colours. Turn homogeneous pairs into nonedges, complement each pair on which the chosen condition bounded the number of nonneighbours, and leave the pairs with a neighbour bound as they stand. For the vertex-dependent constant-bit condition the flip entry is precisely the bit of the distinguished refined colour. All choices refer to the one condition selected per original pair and hence agree. Flip every pattern in the refined list with this same table to obtain $P$. Flipping commutes with restriction, preserves sides, and changes rank-width by at most the number $s$ of refined colours as in Theorem 5. In every resulting permitted graph, each refined cross pair has degree at most one on at least one of its two sides. Hence it excludes $K_{s+1,s+1}$ as a subgraph: its shores would lie in opposite bipartition sides, with two vertices of the same colour in each shore. In particular the component selection lemma applies with an explicit $t$.

**Completing the decision.** For every component choice $D$ in the lemma, each selected pattern is a single vertex, an edge, or a two-edge path. With the sides given, every one is an induced complete bipartite graph or a singleton. Its occurrence persists when additional cross edges are inserted on a fixed vertex set. Therefore $\mathcal A_D$ is closed under arbitrary edge deletion as well as induced vertex deletion. If its clique-width is unbounded, its treewidth is unbounded by the treewidth-to-clique-width upper bound. The grid minor theorem gives subdivisions of walls of arbitrarily large order as **subgraphs**. Take those subgraphs with their inherited colours. The closure just proved makes them permitted, and they have maximum degree three, unbounded treewidth, and hence unbounded clique-width by [GW]. The converse holds by inclusion. Thus it suffices to decide width on the subcubic members of each $\mathcal A_D$. The finite coloured certificate test of Section 6.3 before the flip does exactly this with degree three: include an edge forbiddance for each same-side pair of colours, so every coloured graph being tested respects the given sides. The test is uniform in the palette. Return unbounded if any choice gives unbounded width, and bounded otherwise. On any bounded ordinary output of Theorem 9, Section 3 extracts the grammar and parser. [Grid theorem in wall-subgraph form, Theorem 1.2](https://doi.org/10.1016/j.jctb.2025.09.005)

For a control with arbitrarily many vertices, forbid a three-vertex row-centred wedge on a single row and column colour. The graphs are stars and isolated vertices in disjoint union. For a control on the role of three vertices, a four-vertex induced path is a connected bipartite pattern whose exclusion permits a four-cycle. Deleting one edge of the cycle produces the forbidden path. Thus the edge-deletion argument has a specific failure already at order four; this example establishes no undecidability there. ∎

### 6.17 How the negative tables must grow

**Theorem 19.** There is a computable sequence of ordinary finite lists $F_j$, $j\ge2$, such that every $\mathcal C_{F_j}$ is a minimal hereditary class of unbounded clique-width and every $\mathcal C_{F_i\cup F_j}$ for $i<j$ has rank-width at most $2j+i$. Consequently the number of entries in *every* correct negative table of Theorem 17 tends to infinity with $d$, with a computable threshold for each desired lower bound. This applies more generally to tests that certify unboundedness by containment of specified families, even when the witnessing family itself has bounded width.

**The lists.** Arrange $2j$ independent parts around a cycle, with even parts row colours and odd parts column colours. On each oriented consecutive pair use the comparison $y<f_i(x)$ of Section 6.12. The $f_i$ are arbitrary increasing bijections of the real line, equality at sampled points is excluded, and all nonconsecutive cross pairs are empty. This describes finite coloured bipartite samples. Here is an explicit finite input for Theorem 9 defining exactly these samples. Enumerate all coloured bipartite graphs through order four that fail one of the following conditions.

1. Each edge joins consecutive parts.
2. On each part there is a total preorder given by the intersection of the two neighbourhood comparisons. In increasing order the neighbourhood in the next part grows by inclusion and the neighbourhood in the previous part shrinks by inclusion.

The comparison relation is automatically reflexive and transitive. Failure of totality is witnessed by two vertices of the part and one neighbour witnessing each failed direction, at most four vertices in all. Conversely totality gives a linear order after breaking ties. On each link every neighbourhood is an initial segment of the ordered target and the cut positions increase weakly with the source. Choose increasing source images in the corresponding target gaps and interpolate, as in Section 6.12. Thus testing the enumerated patterns suffices at every order.

**Selecting a single translation.** Also forbid the edgeless transversal with exactly one vertex in each of the $2j$ named parts. The resulting typed class consists *exactly* of the samples with identity on all links except translation by $+1$ on the closing link. In that prototype, nonedges on a transversal would give a strict increase at each step and on the closing link demand that the initial coordinate exceed the last by more than one. This proves necessity.

For sufficiency take any representation by increasing maps and use the ordered block decomposition of Theorem 14. A positive block already has the desired representation. In a fixed-point block the identity comparisons admit a common coordinate order, which can be spaced by gaps greater than one to work with either translation. Consider a negative block in its translation-by-minus-one coordinates. Within each part draw order arcs from smaller to larger. Between consecutive parts draw a forward arc for a nonedge and a backward arc for an edge. An arc records the strict inequality that would be required if the closing map were the identity. A shortest directed cycle has no chord, since either direction of a chord produces a shorter directed cycle. There is no directed triangle: its vertices would all be in one part or on a single link, where transporting the coordinates along that link gives a consistent strict order. The underlying undirected graph of arcs replaces each vertex of the $2j$-cycle by a clique, with all edges along each link. A chordless cycle of length at least four takes at most one vertex per part: two in the same part are adjacent and have identical neighbours outside the pair, forcing a chord. Such a cycle must therefore go exactly once around all parts. The forward direction would be the forbidden edgeless transversal. The backward direction would be an all-edge transversal, impossible in a negative block: the nonclosing links would require successive coordinates to decrease, and the closing link would require the initial coordinate to be smaller still than the final coordinate minus one. Thus the arc digraph is acyclic. Space a topological ordering by gaps greater than one. It represents the block with closing translation $+1$. Finally, translate the finitely many occupied blocks far apart in their original order, with gaps greater than one. All interblock comparisons are then unchanged, including on the closing link. This proves sufficiency.

Compile these patterns, including the transversal, by Theorem 9 with $p=q=j$ to get $F_j$. The ordinary encoding keeps all cross edges, makes each row colour a clique with no edges between different row colours, and makes the columns complete multipartite with the column colours as independent parts. The compiler proves equality with this precise class of encodings, including for graphs with several decodings. For a concrete size bound, put $w_j=\max(3,j+1,2j(j!)^2)$ and $L_j=2j^2+1$. All ordinary output graphs have order at most $D_j=w_j\sum_{h=0}^{L_j}w_j^h$.

**Widths.** The encoded class is itself the translation-by-one prototype of Section 6.12 with these ordinary within-part and nonconsecutive-pair bits. Theorem 14 proves unboundedness and hereditary minimality for this unlabelled age directly. Minimality under forgetting a decoding would not follow merely from a bound on the change in cut rank. Earlier examples of finitely defined minimal classes include the bichain and split permutation graphs. [Atminas, Brignall, Lozin and Stacho](https://doi.org/10.1016/j.dam.2021.02.007)

Now take both an $i$-decoding and a $j$-decoding of the very same ordinary graph, where $i<j$. Any row clique from the $i$-decoding meets at most one row part of the $j$-decoding, since different such parts are anticomplete. Hence some row part $U$ of the $j$-decoding is disjoint from the entire $i$-row side. This works also if one of the $j$ parts is empty. The clique $U$ lies in the union of the $i$ independent column parts of the first decoding, so $|U|\le i$. No alignment of the two decodings has been assumed.

Omit $U$ from the $j$-layout. Its remaining comparison links form a path. Starting at one end, transport coordinates from part to part so each surviving map becomes the identity on this path. All other adjacency bits, including those introduced by the ordinary encoding, are constant on the indicated part pairs or within a part. Create the vertices in coordinate order, breaking ties arbitrarily. On an active link the endpoints have distinct transported coordinates, so the adjacency of each new vertex to earlier vertices of a given part is constant. One permanent label per remaining part and a temporary creation label suffice. This proves clique-width at most $2j$ on the restriction. Restoring at most $i$ vertices increases rank-width by at most $i$ by (1), giving the claimed intersection bound.

**The residual promise.** Each of these inputs satisfies both restrictions of Section 6.13. For monadic dependence, encode an $n$-vertex positive-shift sample by sorting the $2n$ endpoints $x$ and $x+1$. Mark a start by its part and use one additional symbol for an end. The $k$th end matches the $k$th start. Perturb coordinates first to eliminate ties, which preserves all the strict comparisons on the sample. The word now determines every edge, since the only comparisons use an unshifted coordinate or the endpoint at distance one. Thus the number of unlabelled graphs is at most $(2j+1)^{2n}$. A hereditary class with this exponential unlabelled growth bound is monadically dependent. [Braunfeld and Laskowski, *Existential characterizations of monadic NIP*](https://arxiv.org/abs/2209.05120)

For each fixed $q,d$, two consecutive parts give arbitrarily large half-graphs across the parts, with the within-part adjacencies fixed by the ordinary encoding. In any $q$-colouring of such a sample, take $d+2$ matched indices with the same ordered pair of colours as in Section 6.3. With either choice of cross toggle a vertex has more than $d$ cross neighbours. Hence some member fails the $q$-flip degree bound. The slice is hereditary and proper, so minimality gives bounded width there. Theorem 15 with $d=4$ now excludes its specified grid induced minor for each $q$. In particular the finite-table obstruction already occurs among inputs meeting the joint promise.

**Consequence for recognition.** Call a test family $W$ sound if every finitely induced-forbidden class containing $W$ has unbounded clique-width. The family need not itself be finitely defined or unbounded. No sound $W$ can be contained in two distinct classes above: their intersection is the bounded class defined by the actual finite list $F_i\cup F_j$. Thus covering even $n$ of the constructed negative inputs by sound containment tests requires at least $n$ tests. In particular, take $d\ge \max_{2\le j\le n+1}D_j$. Every graph in those $n$ lists lies in $\mathcal K_d$. A table entry $E$ witnessing a negative answer is itself negative by testing it on $E$, and it witnesses $F_j$ exactly by $\mathcal C_E\subseteq\mathcal C_{F_j}$. It can therefore witness at most one of the $n$ lists. In fact minimality forces $\mathcal C_E=\mathcal C_{F_j}$ for that entry. More generally, any sound family contained in $\mathcal C_{F_j}$ must have hereditary closure equal to it: if a permitted $H$ is missing from this closure, $F_j\cup\{H\}$ defines a bounded superclass of the family. This proves the quantitative table claim. An algorithm generating larger tables as $d$ grows remains possible on this evidence.

**A terminating test for the whole infinite family.** Given arbitrary $F$, put $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$. To decide whether *some* $\mathcal C_{F_j}$ lies in $\mathcal C_F$, it suffices to test $2\le j\le 2m+2$. For each such $j$, test the graphs $H\in F$ for prototype membership by the strict-difference algorithm of Theorem 14. Absence of hits for any one $j$ certifies unbounded width on the input. On the input $F_j$ itself only its own class gives this certificate.

Here is the cutoff argument. In a representation of a nonempty $H$ of order $h\le m$ on a circumference $2j$ with $j\ge2m+2$, mark the occupied parts, say $a\le h$ of them. Keep each clockwise gap of length one between successive marks. For longer gaps keep length two if even, three if odd. For a single mark use the full circumference as its gap. The retained lengths sum to an even number at most $3h$ and at least one retained gap has length greater than one. Thus they can be enlarged to *any* even circumference at least $4m+4$ by adding an even increment in that gap. Start at a position of the original row or column parity. This placement keeps part equality, parity and all active links between occupied parts, with their directions. For two marks on a cycle of length at least four at most one of their gaps had length one. For one mark there is no active link. Only the final placement on the enlarged circumference is used.

The occupied comparison graph is a disjoint union of paths and isolated parts. A finite sample on these parts can be realised with the prescribed maps of the new prototype: along each path transport coordinates through the old maps and the new ones successively, with no cycle imposing a further equation. The constant ordinary adjacencies depend only on equality of parts and their parities. Thus $H$ has exactly the same membership for all $j\ge2m+2$, as does the empty graph. This proves the cutoff. It decides a sufficient negative test on unrestricted inputs. For instance the subcubic input of Section 5.2 misses every prototype, each of which contains unbounded row cliques. ∎

### 6.18 Deciding whether substitution gives an actual finite prime list

Let $S(F)$ be the least hereditary class containing $\mathcal C_F$ and closed under substitution of a nonempty member at a vertex of another member. It has bounded clique-width exactly when $\mathcal C_F$ does. Indeed, in an expression for the outer graph replace each creation leaf by an expression for its block, finishing that block with the label of the leaf. Iterating uses the original sufficient budget throughout. The converse is inclusion.

**Theorem 20.** From any finite ordinary $F$ one can decide whether $S(F)$ is finitely induced-forbidden, and on success output its irredundant ordinary list. Every obstruction of order at least three in this output is modularly prime. In both the finite and infinite cases one can construct a finite word automaton whose linear clique-width expressions evaluate to *exactly* the minimal obstructions of $S(F)$, and a unary automaton for their exact orders. Thus the scope test for replacing the original decision by this prime-list decision terminates on every input.

The connection between substitution and minimal prime extensions is due to Giakoumakis. There are structural classifications of graphs with finitely many minimal prime extensions. Here the decision concerns the irredundant obstructions for the *whole input list*, and the word description also applies when that set is infinite. [Giakoumakis, *On the closure of graphs under substitution*](https://www.labri.fr/perso/courcell/CoursMaster/Giakou1997.pdf) · [Giakoumakis and Olariu, *All minimal prime extensions of hereditary classes of graphs*](https://www.sciencedirect.com/science/article/pii/S0304397506007043)

**Which graphs are needed.** For this proof call a graph indecomposable when it has no proper module of size at least two. This includes graphs of order at most two. An induced indecomposable graph in a substitution either lies within a single block or takes at most one representative from each block it meets. Consequently the indecomposable graphs in $S(F)$ are precisely the indecomposable graphs in $\mathcal C_F$. Conversely, a graph belongs to $S(F)$ if each of its indecomposable induced graphs belongs to $\mathcal C_F$. For a decomposable graph contract a proper nonsingleton module to one representative. Both the quotient and the module are smaller induced graphs satisfying the same condition, so induction and one substitution reconstruct the graph. The empty graph is tested directly. Thus the obstruction predicate is
\[
  G\text{ indecomposable},\quad G\notin\mathcal C_F,\quad
  \text{every proper indecomposable induced subgraph of }G\text{ is in }\mathcal C_F .
\]
This is an effective $\mathrm{MSO}_1$ sentence by quantification over a vertex subset and its possible modules. The tests include proper subsets of every size. Forbidding the empty graph, or a singleton, can also be handled immediately.

**Why the automaton covers all obstruction orders.** For an ordered vertex list, its width is the largest binary cut rank of a prefix against its suffix. Linear rank-width is the minimum over such lists. If a prime graph is minimal among prime induced subgraphs retaining a specified $k$-element set $A$, then its linear rank-width is at most $4+4(\max(2,k)-2)$. Here prime means indecomposable of order at least three, as in the structural results below. For $k<2$ add arbitrary marks up to two in a prime graph: minimality persists. For two marks, the Cournier–Ille classification implies that for order at least six, deleting at most two vertices leaves a path or its complement. In Ille's notation, (6.4) on a symmetric binary graph specifies a common bit on all nonconsecutive pairs and its opposite on consecutive pairs; (6.5) allows two further vertices. A path in its path order has prefix ranks at most one. Complementation changes them by at most one, and appending a vertex increases them by at most one. Order at most five is covered directly. [Cournier and Ille, *Minimal indecomposable graphs*](https://www.sciencedirect.com/science/article/pii/S0012365X97000770) · [Ille, *Prime 2-structures*, Theorem 6.12 and (6.4)–(6.5)](https://cdm.ucalgary.ca/article/download/73551/57372/251344)

For $k\ge3$ apply the recursive theorem of Bouaziz, Alzohairi and Boudabbous to the symmetric digraph representing the graph. Modules in it and in the simple graph coincide. We check the increase in prefix ranks in each of its three cases. [*Recursive Construction of the Minimal Digraphs*, pp. 519–539](https://www.oldcitypublishing.com/journals/mvlsc-home/mvlsc-issue-contents/mvlsc-volume-40-number-5-6-2023/) · [Theorem 2.2, three alternatives in the authors' conference paper](https://orbilu.uni.lu/bitstream/10993/44126/1/proceedings_ALGOS2020.pdf)

1. The graph or a single-vertex deletion is already minimal for $k-1$ marks. Append the extra vertex if necessary.
2. A $(k-1)$-minimal graph $J$ containing a mark $y$ gains a mark $x$ and vertices $s_1,\ldots,s_l$, with $l\ge1$. For each $i$, the prefix $\{x,y,s_1,\ldots,s_{i-1}\}$ is a module after deleting $s_i$. In the graph without $s_l$, the full such prefix $M$ is therefore a module replacing $y$ in $J$. Order it as $x,y,s_1,\ldots,s_{l-1}$. For a prefix of size at least two inside $M$, all suffix vertices except possibly the next splitter have constant adjacency on the prefix. This bounds the internal prefix rank by two, including the singleton cuts. Insert this block in place of $y$ in an order of $J$ of width $r$. Outside the block the cuts just repeat the row or column of $y$. For a cut inside the block, take the old cut just after $y$ and duplicate its row over the nonempty block prefix. This simultaneously gives the whole old-to-old and block-to-old part with rank at most $r$. Among the remaining columns, those rows indexed by old vertices are identical across columns because $M$ is a module, and the internal rectangle has rank at most two. Together they contribute at most three. Appending $s_l$ gives width at most $r+4$.
3. In the graph or its complement a path is attached to the smaller graph only through an endpoint $u$ of the path. In that orientation, deleting $u$ leaves the smaller graph disjoint from a path. The smaller graph has linear rank-width at most $r+1$ in either orientation by complementing if necessary. Concatenate the two orders, restore $u$, and return to the original orientation if needed. This costs at most three above $r$.

This proves the stated bound by induction. Given a minimal obstruction of order at least three, mark the vertices of one forbidden copy it contains. A proper prime induced subgraph retaining those vertices would contradict the obstruction predicate. The bound thus applies with $k\le m=\max(\{2\}\cup\{|H|:H\in F\})$. It bounds **obstructions** even if the permitted class has unbounded rank-width.

**Constructing and using the word automata.** Put $r=4+4(m-2)$. A layout with prefix ranks at most $r$ can be constructed by adding one vertex at a time with at most $2^r+1$ labels. After each step store the old vertices in label classes according to their neighbourhood in the suffix: at most $2^r$ distinct rows occur. Use a spare label for the next vertex, join it to its old neighbour classes, then merge classes with equal remaining suffix rows. Existing classes never need to split. The names of the surviving classes can be chosen anew by retaining one old name per merged class. Section 2 compiles the obstruction sentence at this budget; restrict to linear expressions by recording the automaton state of the current graph in a finite word automaton. Start with the empty graph. A creation step appends a singleton by disjoint union, and the other letters perform one join or relabelling. Every accepted word evaluates to an obstruction, and the proved layout bound supplies an accepted word for every obstruction.

Map a vertex addition to a unary letter and every other operation to the empty word. The image is a regular unary language whose lengths are exactly the orders of the minimal obstructions. Finiteness, and in the finite case its greatest length, are decidable by finite-state reachability after eliminating empty transitions. If the language is empty return the empty forbidden list. Otherwise in the finite case enumerate graphs through that greatest length, retaining those satisfying the predicate. In the infinite case the unary automaton specifies the eventual period and residues, and a word of each accepted order can be recovered by finite-state search with a counter up to that order. Testing mere infinitude of the original expression words would give a wrong answer because many words describe one graph.

**Comparing two arbitrary inputs, including infinite prime bases.** Given finite $D,F$, one can decide $S(D)\subseteq S(F)$ and return an ordinary witness when containment fails. Indeed, failure is equivalent to the existence of an indecomposable $G\in\mathcal C_D$ containing some $H\in F$. Necessity follows by taking an indecomposable witness inside a graph in the difference, using the membership criterion above and heredity of $S(D)$. Sufficiency follows from the description of its indecomposable members. Check orders at most two directly. Otherwise minimise an induced prime host retaining the marked copy of $H$. The host still avoids $D$ and has the linear rank-width bound above with $k=|V(H)|$ (enlarge the mark set to two if needed). Test the fixed-budget automaton for such a host. Its nonempty branch provides the witness, and finite-list iteration decides containment. In particular, equality of substitution closures is decidable even when neither closure has a finite prime basis. If $D$ is a known unbounded input and this test succeeds, it certifies unboundedness for $F$; containment in the opposite direction transfers a known sufficient width budget from $D$. This uses the ordinary lists themselves and requires no presentation of their closures as finite lists.

**The dependence on the number of marked vertices has the right order.** Every split graph with a specified clique $X$ and independent set $Y$ occurs induced in a minimal prime extension of a clique of order $2|X|+|Y|+3$. To construct the extension, use a stable set of columns consisting of $Y$, one private column for each $x\in X$, and two extra columns. With $c=|X|+|Y|+2$ columns, create a clique $R$ of rows with the following distinct column neighbourhoods: the empty set, each of the $c$ singletons, and one set for each $x$. For $x$ take its original neighbours in $Y$, its private column, and the first extra column. The second extra column is absent from all these last sets, so every row misses some column. The rows for $X$ and the original columns for $Y$ induce the prescribed split graph.

The full graph is prime. A module contained in a single side has size at most one, since the rows have distinct neighbourhoods and the singleton rows distinguish the columns. A module meeting both sides and containing a column $j$ must contain every row missing $j$: any outside row sees the row in the module and must therefore see every column in it. In particular it contains all singleton rows except possibly the one for $j$. Every column adjacent to an included row must be in the module as well, since any outside column misses its included column. Thus all columns lie in the module, and every row does too since every row misses a column. Moreover $R$ is the unique clique of its order: each column misses the empty row and a singleton row for another column, and two columns are nonadjacent. A proper induced subgraph containing a clique of order $|R|$ must therefore retain all rows and omit some column $j$. The empty row and the singleton row for $j$ are then twins, ruling out primality. This verifies induced minimality for the *unmarked* forbidden clique.

In particular the linear upper estimate for the layout width cannot be replaced by a sublinear one in the largest forbidden order. Take $|X|=|Y|=n$ and choose the cross edges independently with probability one half. At every cut with at least $2n/3$ vertices on each side there is a cross-part square submatrix of order $s=\lfloor n/3\rfloor$ on opposite sides of the cut. Indeed one side contains at least $n/3$ vertices of one part; if the opposite side has too few of the other part, interchange the parts, using the lower bound on the opposite side's size. Choose this submatrix from the cut alone. The chance its binary rank is at most $u=\lfloor n/12\rfloor$ is at most $2^{2su-s^2}$, by factoring any rank-at-most-$u$ matrix as an $s\times u$ times a $u\times s$ matrix. A union bound over at most $2^{2n}$ cuts tends to zero. Every subcubic decomposition with $2n$ leaves has a balanced cut of this kind: at a leaf-weighted centroid each incident branch has at most $n$ leaves and one has at least $2n/3$. Thus some such split graph has rank-width greater than $u$. The larger prime extension inherits this lower bound by induced containment and is minimal for $K_{3n+3}$. The same lower bound occurs on **bounded Q47 inputs**: also forbid an independent set larger than the entire extension, say of order $5n+6$. Ramsey's theorem bounds the permitted orders, and the extension is still a minimal obstruction to the substitution closure. Both input forbiddances have substitution templates of order two.

**Controls on the decision.** For $F=\{K_4,P_4\}$ the output is exactly $\{P_4\}$. The starting class contains $K_2$ and its complement, so substitution generates all cographs; the prime $P_4$ remains forbidden. For $F=\{K_4\}$ alone the prime basis is infinite, as shown by Brandstädt, Hoàng and Vanherpe; the permitted class contains all bipartite walls. Thus testing finiteness separately for each input member would reject the first case incorrectly. There are also bounded inputs with infinite prime basis: take $\mathcal V$ of Section 6.10. Its substitution closure is bounded and closed under disjoint union because $\mathcal V$ contains the edgeless pair. A finite basis for that closure would give a finitely defined disjoint-union-closed superclass of $\mathcal V$ of bounded width, contrary to the tripod-forest argument there. Hence an infinite result in this algorithm is compatible with both Q47 answers. [Brandstädt, Hoàng and Vanherpe, *On minimal prime extensions of a four-vertex graph in a prime graph*](https://www.sciencedirect.com/science/article/pii/S0012365X04003334) ∎

### 6.19 Simultaneous connectedness of forbidden graphs and their complements

**Theorem 21.** Let $J(F)$ be the closure of $\mathcal C_F$ under disjoint union and complete join. Assume $F$ does not contain the empty graph. The class $J(F)$ is finitely induced-forbidden exactly when **both** $A(F)$ and $A(\bar F)$ from Proposition 12 are finitely induced-forbidden, where $\bar F$ complements each member of the list. In the finite case an actual list for $J(F)$ consists entirely of graphs that are connected and have connected complements. Its bounded-width verdict equals that of the input. In particular, the entire coloured bipartite source language of Theorem 9, with arbitrary finite palettes and forbidden pattern orders, reduces effectively to this ordinary connected and co-connected input domain.

To see the width equivalence, evaluate each original expression and finish each operand with one uniform label. When combining the operands, give their two uniform output labels distinct names and join them if required. The full expression uses at most $\max(k,2)$ labels if $k$ sufficed for $\mathcal C_F$. The reverse direction is inclusion. Heredity follows by restricting each construction to the selected vertices. A nonempty graph in $J(F)$ which is connected and co-connected must itself be in $\mathcal C_F$: neither a disjoint union nor a complete join of two nonempty operands has both properties. Conversely any graph whose nonempty connected and co-connected induced subgraphs all belong to $\mathcal C_F$ is in $J(F)$, by splitting into components or complement components and inducting on order. This gives a direct minimal-obstruction test over all subsets.

**Large obstructions come from just one connectivity test.** Put $m=\max(\{1\}\cup\{|V(H)|:H\in F\})$ and $b=5m(2m+4)$. At orders greater than $b$, the minimal obstructions to $J(F)$ are precisely the minimal obstructions to $A(F)$ together with the complements of the minimal obstructions to $A(\bar F)$ at those orders.

First, if a connected and co-connected graph on at least five vertices has a cut vertex $v$, its complement has at most two cut vertices. Indeed, for a complement cut vertex $w$ we have $w\ne v$. If removing $w$ leaves vertices in two or more components of $G-v$, the complement on $V(G)\setminus\{v,w\}$ is connected by the complete cross edges. Thus $v$ must be isolated in $\bar G-w$, and $w$ is its unique neighbour in $\bar G$. The only other possibility is that $G-v$ had exactly two components and one was the singleton $\{w\}$. At this order at most one such singleton can occur. Swapping the two graphs gives the symmetric statement.

Now let $G$ be a minimal obstruction to $J(F)$ of order greater than $b$. It is connected and co-connected and contains a forbidden copy on some $S$ of size at most $m$. Every vertex outside $S$ must be a cut vertex in $G$ or in its complement: otherwise its deletion still has both connectivity properties and contains the copy. If both graphs had cut vertices there could be at most four such vertices in total by the preceding argument, whereas $|G|-m>4$. Work in the orientation in which all vertices outside $S$ are cut vertices, complementing $F$ as well if necessary. The block-tree count in Proposition 12 uses only this condition. It gives a path outside $S$ of at least $2m+4$ degree-two internal vertices whose incident edges are bridges. For every non-cut vertex $z$, the connected graph $G-z$ still contains internal vertices at distance at least three, since $z$ is outside the interior and deletion cannot shorten distances. Its complement is connected: any graph with disconnected complement is a complete join and has diameter at most two. By minimality for $J(F)$ the graph $G-z$ therefore belongs to $\mathcal C_F$ in this orientation. The one-sided minimality test of Proposition 12 proves that $G$ is a minimal obstruction to $A(F)$, as claimed.

In the reverse direction a one-sided minimal obstruction of order greater than $b$ has the same long bridge path by Proposition 12. It is connected and co-connected by diameter, contains a forbidden copy, and every proper connected induced subgraph is permitted. Hence it is minimal for the two-sided closure. This proves the equality at large orders. Run Proposition 12 in both orientations. If either test finds infinitely many obstructions its bridge family gives arbitrarily large obstructions of $J(F)$ by the equality. If both succeed, enumerate the two-sided minimal obstructions through $b$; these give the exact finite list.

**Application to the reduction.** If $\mathcal C_F$ excludes both a path $P_s$ and its complement for some $s\ge4$, both finiteness tests succeed. Otherwise one orientation would yield obstructions of unbounded order with arbitrarily long bridge paths, since Proposition 12 increases the same path indefinitely. An obstruction long enough to contain a proper $P_s$ cannot be one-sided minimal: the connected graph $P_s$ already lies outside that one-sided closure.

For the ordinary output of Theorem 9 such an $s$ always exists. In its encoding the rows form at most $p$ cliques, and columns induce a complete multipartite graph with at most $q$ parts. An induced path meets the row cliques in at most $2p$ vertices. If it uses at most one column part, it has at most $2p+1$ column vertices by independence. If it uses more than one, it uses at most two by triangle-freeness, and each contributes at most two vertices by the path degree bound. The complement has the same argument with the roles interchanged. One may therefore take $s=4\max(p,q)+6$. This proves the asserted reduction on *every* coloured bipartite input. If a further integer $d\ge2$ is prescribed, apply the inner substitution of Theorem 13 after this construction. The input to that substitution is now closed under disjoint union and complete join, and its substitutions by $\mathcal K_d$ still have both closure properties by combining the two outer graphs first. The resulting minimal forbidden graphs are simultaneously connected, co-connected, of order greater than $d$, and have no module of size $2,\ldots,d$. For a source class lacking a singleton use the bounded class of all cographs as the outer class in this last normalization; its substitutions by $\mathcal K_d$ are exactly $\mathcal K_d$, with the same bounded answer. None of these reductions requires selecting a layout of a particular permitted graph. ∎

## 7. Exact remaining obligation

| Requirement from Q47 | Status established here |
|---|---|
| Equivalence of successful grammar and bounded clique-width | Proved |
| Exact grammar at any supplied sufficient budget | Constructed and proved |
| Terminating parser for every permitted graph after success | Constructed and proved |
| Effective sufficient-budget extraction on every positive input | Proved by Theorem 2 and the increasing-rank-width search |
| Possibility of decidable existence but impossible extraction | Ruled out |
| Counterexample for every budget on a class already proved unbounded | Uniform procedure given; explicit family also given for \(F_3\) |
| Separation from a uniform bound on interval axes | Proved in both directions |
| Recognition on classes excluding a biclique subgraph, or their complements | Decided in Section 6.1 |
| Existence of an unbounded array with specified MSO bond rule and arbitrary column word | Decided in Section 6.2 |
| Boundedness after a fixed number of colour groups and a fixed degree bound | Decided in Section 6.3 |
| Unboundedness on every monadically independent input | Finite certificate found by Section 6.4 |
| Finite forbidden-matrix upper approximation of all cross-part graphs preserving bounded width | Ruled out in Section 6.5 |
| Unboundedness witnessed by permitted powers of cycles, with unrestricted length and power | Decided in Section 6.6, equivalently by an irrational circle threshold |
| Translation of finitely many colour-preserving bipartite patterns to an ordinary width-equivalent input | Constructed with an explicit finite bound in Section 6.7 |
| Occurrence of a given circle graph as a vertex-minor of some permitted graph | Decided in Section 6.8, with a width bound on exclusion |
| Recognition under a logical description promised to have a finite induced basis | Undecidable even under the single-additional-obstruction promise of Section 6.9 |
| Finite connected forbidden list preserving the permitted connected graphs | Decided and constructed when possible in Section 6.10, with an obstruction to bounded-width upper approximations |
| Reduction of unrestricted recognition to lists whose forbidden graphs have no modules of sizes $2,\ldots,d$ | Constructed uniformly for every $d\ge2$ in Section 6.11 |
| Boundedness for permitted samples on a fixed cycle of ordered parts | Decided in Section 6.12, with effective positive outputs |
| Arbitrarily large induced square grid minors after a fixed number of adjacency groups is allowed | Decided by an explicit single-grid cutoff in Section 6.13 |
| Exact translation from finite forbidden permutation patterns to a finite list defining their inversion graphs with all realisers respected | Necessary and sufficient effective tests in Section 6.14, preserving the width decision |
| Undecidability when all irredundant forbidden graphs have a fixed substitution-template bound | Ruled out by Theorem 17; it also computes an input-independent counterexample order at each specified rank in that domain |
| Coloured bipartite source lists through order three with arbitrary finite palettes | Decided uniformly in Theorem 18, including disconnected patterns |
| Uniform finite catalogue of sound containment tests on unrestricted finite inputs | Ruled out by Theorem 19, with an effective test for its infinite family of finitely defined minimal classes |
| Width-preserving substitution closure given by an actual finite prime list | Decided and compiled whenever possible by Theorem 20, with an exact obstruction automaton and decidable containment between any two such closures |
| Actual finite list after closure under both disjoint union and complete join | Decided by Theorem 21; the construction always succeeds on Theorem 9 outputs |
| Total recognition for arbitrary finite \(F\) | **Not established** |
| Undecidability reduction producing the actual finite \(F\) | **Not established** |

The one unresolved decision predicate is

\[
\boxed{\text{Given finite }F,\text{ decide whether }\exists r\ge1\ R(F,r).}
\]

Each test \(R(F,r)\) terminates. The positive search extracts the required outputs. By Theorem 15 and Proposition 6 it suffices to decide this predicate under the joint dependence and grid-exclusion promise of Section 6.13. Theorem 5 decides whether any fixed number of colour groups can expose bounded-degree witnesses, with four as a universal sufficient degree bound. Proposition 4 recognizes certain dense witnesses beyond that test. Completeness of the combined negative searches, a different total decision procedure, and an undecidability reduction for the ordinary finite-list input all remain unproved here.

## References

- **[OS]** Sang-il Oum and Paul Seymour, *Approximating clique-width and branch-width*, Journal of Combinatorial Theory, Series B 96 (2006), 514–528. [Author PDF](https://web.math.princeton.edu/~pds/papers/rankwidth/paper.pdf). Proposition 6.3 is the width comparison.
- **[O]** Sang-il Oum, *Rank-width and vertex-minors*, Journal of Combinatorial Theory, Series B 95 (2005), 79–100. [Author preprint](https://mathsci.kaist.ac.kr/~sangil/pdf/vminor1.pdf), [2009 corrigendum](https://mathsci.kaist.ac.kr/~sangil/pdf/vertexminor-corrigendum.pdf). Theorem 5.4 gives the explicit obstruction-size bound; the corrigendum repairs an inequality in the proof of Lemma 5.3 without changing this bound.
- **[CO]** Bruno Courcelle and Sang-il Oum, *Vertex-minors, monadic second-order logic, and a conjecture by Seese*, Journal of Combinatorial Theory, Series B 97 (2007), 91–126. [Published paper](https://www.labri.fr/perso/courcell/Textes1/BC-Oum%282007%29.pdf), [DOI](https://doi.org/10.1016/j.jctb.2006.04.003). Theorem 6.5(2) gives the vertex-minor sentence; the proof of Lemma 6.9 explicitly constructs the automaton from the integer budget and the sentence.
- **[DJP]** Konrad K. Dąbrowski, Matthew Johnson, and Daniël Paulusma, *Clique-Width for Hereditary Graph Classes*, Surveys in Combinatorics 2019, 1–56. [arXiv:1901.00335](https://arxiv.org/abs/1901.00335), [DOI](https://doi.org/10.1017/9781108649094.002).
- **[GW]** Frank Gurski and Egon Wanke, *The Tree-Width of Clique-Width Bounded Graphs without \(K_{n,n}\)*, WG 2000, LNCS 1928, 196–205. [Publisher page and theorem in abstract](https://link.springer.com/chapter/10.1007/3-540-40064-8_19).
- **[AC]** Abhijin Adiga and L. Sunil Chandran, *Representing a cubic graph as the intersection graph of axis-parallel boxes in three dimensions*, SIAM Journal on Discrete Mathematics 28(3) (2014), 1515–1539. [arXiv:1108.5635](https://arxiv.org/abs/1108.5635), [DOI](https://doi.org/10.1137/120861795).
- **[DL]** Maël Dumas and Aliaume Lopez, *Well-Quasi-Ordered Classes of Bounded Clique-Width*, LICS 2026, LIPIcs 380, Article 38. [Full conference text](https://drops.dagstuhl.de/storage/00lipics/lipics-vol380-lics2026/html/LIPIcs.LICS.2026.38/LIPIcs.LICS.2026.38.html).
- **[B]** Samuel Braunfeld, *The undecidability of joint embedding and joint homomorphism for hereditary graph classes*, Discrete Mathematics and Theoretical Computer Science 21:2 (2019), Article 9. [Paper](https://dmtcs.episciences.org/articles/5923/download).
