# Q15 resolved: bounded axiom-link reachability is PSPACE-complete

## 1. Classification

**Theorem.** For cut-free, unit-free multiplicative linear logic without Mix, with the ordered formula forest, atom labels, and literal identities fixed, reachability between two correct axiom linkings by gestures changing at most \(k\) old axiom pairs is:

| Budget regime | Decision complexity |
|---|---|
| Any fixed integer \(k\ge 2\) | **PSPACE-complete** |
| \(k\ge 2\) supplied in binary | **PSPACE-complete** |

The lower bounds use polynomial-time many-one reductions that produce two correct endpoints. They therefore hold under the correctness promise in the request. The upper bounds also apply to the total decision problem that rejects inputs with incorrect endpoints.

The proof below constructs an explicit reduction from unit-jump rewiring. It proves that **every correct intermediate unit-free linking** has a prescribed form, establishes the exact number of changed axiom pairs, and handles the supplied target linking rather than merely some linking with the same projection.

For a particular instance with \(n\) axiom pairs, \(k\ge n\) makes the answer yes: the two promised correct endpoints are adjacent. This does not affect the worst-case classification when the budget is part of the input.

## 2. Polynomial-space decision algorithm

Let \(v\) be the number of formula vertices and let \(n_a\) be the number of positive leaves labelled by atom \(a\). Correct endpoints imply that the negative count for \(a\) is also \(n_a\). Write

\[
n=\sum_a n_a,
\qquad
M=\prod_a n_a!\le n!.
\]

There are exactly \(M\) atom-respecting perfect matchings before imposing correctness. A matching can be stored as an array specifying the negative partner of each positive leaf, using \(O(n\log(n+1))\) bits.

All the following subroutines use polynomial space:

1. Enumerate atom-respecting matchings by enumerating a permutation for each atom label.
2. Compute \(d(L,L')=|L\setminus L'|\) by comparing the partner arrays.
3. Check correctness by enumerating all binary par switchings. For each switching, construct its formula edges and axiom edges, and test whether the graph is connected and acyclic. Store only the current switching and graph search data. This takes \(O(v\log(v+1))\) working bits; enumerating exponentially many switchings does not require storing them simultaneously.

Here is an explicit deterministic reachability algorithm. Restrict all quantified states to correct matchings and define

\[
R_0(U,V)\iff U=V\ \lor\ d(U,V)\le k,
\]

\[
R_{j+1}(U,V)\iff
\bigvee_{W\text{ correct}}
\left(R_j(U,W)\land R_j(W,V)\right).
\]

By induction, \(R_j(U,V)\) holds exactly when a path of length at most \(2^j\) connects \(U\) and \(V\). Every reachable pair has a simple path of length at most \(M-1\), so evaluate \(R_q(P,Q)\), where

\[
q=\left\lceil\log_2\max(1,M)\right\rceil.
\]

Evaluate the disjunction sequentially, retaining only the current candidate \(W\), and evaluate the two recursive calls sequentially. The recursion has depth \(O(n\log(n+1))\). Each stack frame needs \(O(n\log(n+1))\) bits for matchings and enumeration counters. Together with correctness testing and the binary budget, the working space is

\[
O\!\left(n^2\log^2(n+1)+v\log(v+1)+\operatorname{bits}(k)\right).
\]

This is polynomial in the explicit input length. The budget may be capped at \(n\); its binary encoding causes no difficulty. The algorithm proves membership in PSPACE for both regimes.

## 3. The precise hardness source

Heijltjes and Houston prove PSPACE-hardness of reachability of correct **unit-only**, cut-free MLL nets without Mix under single-jump rewiring [HH16]. A jump goes from a bottom leaf to a formula vertex. Definition 3.1 gives switching-tree correctness and Definition 3.5 gives the move. Definitions 8.4 and 8.6 and Proposition 8.5 supply correct explicit endpoints; Lemmas 8.9 and 8.15 and Theorem 9.1 prove the reachability equivalence and polynomial construction time.

We will use the restriction in which every jump targets a \(1\)-leaf. The following preprocessing establishes its hardness directly, even starting with arbitrary formula-vertex targets.

**Lemma 0 (restriction to \(1\)-targets).** Single-jump reachability with arbitrary targets reduces in linear size to single-jump reachability with only \(1\)-targets.

**Proof.** For each original formula vertex \(v\), retain a vertex \(c_v\) with the same constructor or unit, add a fresh tensor vertex \(w_v\), and add a fresh \(1\)-leaf \(z_v\). Make \(c_v,z_v\) the children of \(w_v\). If \(v\) originally had children \(a,b\), the children of \(c_v\) are now \(w_a,w_b\). The new forest roots are \(w_v\) for the original roots \(v\).

Translate a jump from bottom \(b\) to vertex \(v\) into the jump \(c_bz_v\). Both endpoints of the translated instance use these designated fresh targets.

In every switching, the retained edges \(w_vc_v\) and \(w_vz_v\) form a three-vertex tree. These trees have disjoint vertex sets. Contract each to its corresponding original vertex \(v\). The result is exactly the original switching graph, with its original jumps. Keep distinct edges distinct during contraction, including any loops or parallel edges that arise; these still obstruct being a tree. Contracting the specified tree edges then preserves and reflects the property of being a tree. Thus the designated translation preserves correctness.

More generally, every possible \(1\)-target in the new forest is either some \(z_v\), or \(c_v\) when \(v\) was itself a \(1\)-leaf. Project either target to \(v\). The same contraction proves correctness equivalence for every such linking. Every restricted single-jump move therefore projects to either no change or one correct original jump change. Conversely, every original jump change lifts to a single change between designated fresh targets. A lifted path begins and ends at the designated translations of the supplied endpoints. This proves reachability equivalence and the linear size bound. ∎

Apply Lemma 0, and call its output the source instance for the remainder of the proof. All its jumps, including those in arbitrary intermediate states, now target \(1\)-leaves.

Let a source forest \(\Gamma\) have named bottom leaves

\[
b_1,\ldots,b_B
\]

and named \(1\)-leaves

\[
u_1,\ldots,u_T.
\]

Take \(B,T\ge1\), as in the hard source family. A source state is a function

\[
\ell:\{1,\ldots,B\}\longrightarrow\{1,\ldots,T\},
\]

giving jump edges \(b_i u_{\ell(i)}\). It is correct precisely when every switching graph is a tree. Source adjacency changes \(\ell\) at exactly one argument while keeping both states correct.

Use the source’s binary formula trees and fix an order of its roots and children. Ordering does not change any undirected incidence relation. If an iterated connective is written without parentheses, choose a fixed binary bracketing. An all-tensor tree connects all its argument roots. An all-par tree connects its root to one chosen argument root and leaves each other argument root on a separate path; every argument can be the chosen one. Therefore bracketing changes only tree subdivisions and attachments, preserving correctness for every jump function. No jump targets an internal connective in this restricted source.

## 4. The unit-free construction

Fix the target budget \(k\ge2\), and set

\[
r=\lfloor k/2\rfloor.
\]

Then

\[
\boxed{2r\le k<4r.}
\]

For every \(i\in\{1,\ldots,B\}\) and \(a\in\{1,\ldots,r\}\), choose a distinct atom label \(p_{i,a}\). Define

\[
N_i=\bigotimes_{a=1}^{r}p_{i,a}^{\perp},
\qquad
C_i=\mathop{\text{⅋}}_{a=1}^{r}p_{i,a}.
\]

Each iterated connective has fixed binary parentheses. When \(r=1\), these formulas are single literals, not unary connectives. Copies of a formula have distinct named vertices and leaves.

Construct a fixed forest \(\widehat\Gamma\) as follows:

1. Replace bottom \(b_i\) by one copy \(N_i^0\).
2. Replace each \(1\)-leaf \(u_j\) by
   \[
   H_j=\bigotimes_{i=1}^{B}C_i^j,
   \]
   where \(C_i^j\) is a separate copy of \(C_i\). If \(B=1\), set \(H_j=C_1^j\).
3. For every \(i\), append \(T-1\) additional formula roots
   \[
   N_i^1,\ldots,N_i^{T-1}.
   \]
   These are copies of \(N_i\), called dummy roots. Order them lexicographically by their indices.
4. Keep all original tensor and par vertices, their child order, and the order of the original roots. A replaced leaf's parent edge, if present, is incident to the root of its replacement.

For each label \(p_{i,a}\), there are exactly \(T\) positive leaves and \(T\) negative leaves. A candidate matching is therefore a collection of bijections, one for each \((i,a)\), from negative-copy indices \(s\in\{0,\ldots,T-1\}\) to positive-copy indices \(j\in\{1,\ldots,T\}\).

The construction has no units and no cuts. Its axiom links always join dual literals with the same atom label.

## 5. Rigidity of every correct linking

The following statement controls arbitrary intermediate matchings.

**Lemma 1.** For every correct linking of \(\widehat\Gamma\) and each \(i\), there is a bijection

\[
\pi_i:\{0,\ldots,T-1\}\longrightarrow\{1,\ldots,T\}
\]

such that, for all \(s,a\), the negative \(p_{i,a}\)-leaf of \(N_i^s\) is paired with the positive \(p_{i,a}\)-leaf of \(C_i^{\pi_i(s)}\).

In particular, all \(r\) leaves of a given negative tensor tree are paired to leaves of one positive par tree, with the same target index for every atom label in that tree.

**Proof.** A switching of an all-par binary tree with \(r\) leaves partitions its vertices into \(r\) paths, each with exactly one literal leaf. To see this, every internal vertex has one retained child edge, and repeatedly following that edge terminates at a leaf. Its undirected degree in the switched tree is at most two. Exactly one path includes the root. Any chosen leaf can be on that path: at each vertex on the path from the root to that leaf, select the child toward the leaf.

Fix \(i\) and a dummy root \(N_i^s\), with \(s>0\). Suppose that no positive par tree \(C_i^j\) has all its leaves paired to leaves of this dummy. For each \(j\), choose a positive leaf of \(C_i^j\) whose negative partner is not a leaf of \(N_i^s\). Choose the par switching of \(C_i^j\) so that its root is connected to this chosen leaf. These choices are independent across the distinct par trees. Choose all remaining par switchings arbitrarily.

Every positive leaf paired to a leaf of \(N_i^s\) now belongs to a par path that does not reach the root of its positive tree. That path has no second literal leaf and hence no second axiom edge. The tensor tree \(N_i^s\), its \(r\) axiom edges, and those \(r\) par paths consequently form a connected subgraph with no edge to any remaining vertex. There is no parent edge at \(N_i^s\), because it is an appended formula root. The positive par roots are outside this subgraph. This switching is disconnected, contradicting correctness.

Thus every dummy root is paired to all the leaves of one positive par tree. Different dummy roots must select different positive trees, since the axiom pairs form a perfect matching. The \(T-1\) dummy roots use \(T-1\) of the \(T\) positive trees. The leaves of the sole remaining positive tree must all be paired to the real negative tree \(N_i^0\). This gives \(\pi_i\).

When \(T=1\), there are no dummy roots and the unique negative copy of each atom directly forces the same conclusion. When \(r=1\), the par paths are single literal vertices. Both cases are included. ∎

Call a matching satisfying this lemma **uniform**. The lemma proves uniformity for every correct linking, regardless of the sequence of gestures used to reach it.

## 6. Exact correctness correspondence

For a uniform linking \(L\), define its projection to a source jump function by

\[
\rho(L)(i)=\pi_i(0).
\]

**Lemma 2.** A uniform linking \(L\) is correct if and only if \(\rho(L)\) is a correct source unit net.

**Proof.** Fix any switching of the original par vertices and any choices at all new par vertices. Consider the vertices of a matched pair of formula trees

\[
N_i^s,\quad C_i^{\pi_i(s)},
\]

with their retained formula edges and \(r\) axiom edges. The negative tensor tree is connected. The switched positive par tree consists of \(r\) separate paths, each with one leaf. Every such path is attached to the negative tree by its one axiom edge. Their union is therefore a tree.

Its only possible edges to other formula vertices are at the two formula roots. For \(s>0\), the negative root has no parent. Delete this tree except for its positive root; this deletes only a tree attached at a single vertex.

For \(s=0\), keep the unique path between the negative and positive roots and delete its other branches. Shorten the path to one edge while preserving its two endpoints. Retain the negative root as the vertex corresponding to \(b_i\).

For each \(j\), the outer tensor vertices of \(H_j\), together with the roots of all \(C_i^j\), form a tree. Contract its edges to a single vertex corresponding to \(u_j\). If \(B=1\), this tree is just the root of \(C_1^j\).

The resulting graph is exactly the original switching graph with jump edges

\[
b_i u_{\pi_i(0)}.
\]

Deleting trees attached at one vertex and contracting tree edges preserve the property of being a tree in both directions. Equivalently, reverse the described operations: expand vertices into trees, subdivide jump edges, and attach trees at single vertices. None of these operations introduces or removes a cycle or changes whether all vertices are connected.

This correspondence holds for every choice at the new par vertices and every original switching. Thus all expanded switching graphs are trees exactly when all projected switching graphs are trees. ∎

It follows that the complete set of correct linkings of \(\widehat\Gamma\) is described exactly by:

- a correct source jump function \(\ell\); and
- for each \(i\), a bijection assigning its \(T-1\) dummy roots to the \(T-1\) targets other than \(\ell(i)\).

For each correct \(\ell\), there are exactly \(((T-1)!)^B\) correct linkings projecting to it.

## 7. Exact edit costs and path correspondence

### 7.1 Every allowed gesture projects to at most one jump change

For any two correct expanded linkings \(L,L'\), let their bijections be \(\pi_i,\pi_i'\). The edit metric from the request is exactly

\[
\boxed{
|L\setminus L'|
=r\sum_{i=1}^{B}
\left|\{s:\pi_i(s)\ne\pi_i'(s)\}\right|.
}
\]

Changing the assigned positive tree of a negative tree changes precisely its \(r\) old axiom pairs. Different negative trees contribute different old pairs, proving the formula.

Two bijections between the same finite sets cannot differ at exactly one argument: the displaced value would have either zero or two preimages. Consequently, changing \(\pi_i\) costs at least \(2r\) old axiom pairs.

Since \(k<4r\), a gesture of budget \(k\) changes \(\pi_i\) for at most one index \(i\). Its two projections either coincide or differ in one source jump. Both projections are correct by Lemma 2. Therefore every allowed expanded gesture projects to a stationary step or a legal source move.

This applies to arbitrary simultaneous endpoint re-pairings. In particular, an expanded path cannot bypass source reachability constraints by visiting a nonuniform correct matching: Lemma 1 excludes every such matching.

### 7.2 Every source move lifts to one allowed gesture

Suppose a source move changes \(\ell(i)=j\) to \(j'\ne j\). In any expanded linking projecting to the old state, \(C_i^{j'}\) is paired to one particular dummy \(N_i^s\), with \(s>0\).

Exchange the targets of \(N_i^0\) and \(N_i^s\), pairing each of their \(r\) leaves to the identically labelled leaf of the other positive tree. Exactly \(2r\) old pairs disappear. The resulting linking projects to the new source state and is correct by Lemma 2. Because \(2r\le k\), this is one permitted gesture.

### 7.3 The supplied endpoints are preserved

For every correct source linking \(\ell\), choose a canonical lift \(\widehat\ell\): set \(\pi_i(0)=\ell(i)\), and assign dummy indices \(1,\ldots,T-1\), in increasing order, to the remaining target indices, also in increasing order. This is computable in polynomial time and is correct by Lemma 2.

Lift a source path starting at the canonical initial lift using §7.2. At its end, the dummy assignments may differ from those in the canonical target lift. For each \(i\), correct this permutation by transposing the assignments of two dummy roots at a time. Each transposition changes exactly \(2r\) old pairs, keeps \(\pi_i(0)\) fixed, and preserves correctness by Lemma 2. It is therefore allowed.

Thus the set of correct expanded linkings with any one fixed projection is connected by permitted gestures. In particular, the lifted path can be completed to the actual supplied target lift.

Combining all three parts gives the exact reduction:

\[
\boxed{
\ell_P\text{ and }\ell_Q\text{ are source-reachable}
\iff
\widehat\ell_P\text{ and }\widehat\ell_Q
\text{ are reachable with budget }k.
}
\]

## 8. Polynomial size, fixed budgets, and binary budgets

The transformed forest has exactly \(BTr\) axiom pairs and \(O(|\Gamma|+BTr)\) formula vertices. Vertex identities and atom labels can be assigned using polynomially many bits.

For each **fixed** \(k\), the integer \(r=\lfloor k/2\rfloor\) is constant. The reduction is therefore polynomial in the explicit source input. Since the source is PSPACE-hard, the target problem is PSPACE-hard for every fixed \(k\ge2\).

For the **binary-budget** version, output \(k=2\). This gives a polynomial reduction immediately. There is no need to expand a forest proportionally to an arbitrarily large numerical value supplied in binary.

Together with §2, these lower bounds prove the classification in §1.

### Checks on the logical fragment

The additional dummy formulas are additional sequent roots, not uses of the Mix rule. Lemma 2 proves that every switching is a single tree, including every dummy root. Global connectedness is also exactly what forces the rigidity in Lemma 1.

As an independent edge-count check, let \(t_\Gamma\) and \(p_\Gamma\) count the source tensor and par vertices. A source switching has

\[
B+T+t_\Gamma+p_\Gamma\text{ vertices},
\qquad
B+2t_\Gamma+p_\Gamma\text{ edges}.
\]

Being a tree implies \(t_\Gamma=T-1\). The expanded forest has

\[
(T-1)+T(B-1)+BT(r-1)=BTr-1
\]

tensor vertices and \(BTr\) axiom pairs, as required by the tree edge count for a unit-free net without Mix.

No distances in the formula forest enter the construction or its edit counts. The ordered trees and all leaf identities remain fixed throughout each reconfiguration instance.

## 9. Relation to the two examples in the request

For the tensor-of-positive-literals/par-of-negative-literals example, every switching contracts to a central tensor tree with separate par paths attached by the matching edges. Every atom-respecting permutation is correct. Transpositions change two old pairs and generate all permutations, giving one connected reconfiguration graph for \(k\ge2\).

For the two-copy example with \(m\) distinct atoms, choosing the retained leaf independently in the two target par trees forces both source-block assignments to be complementary for every atom. If two target roots could select leaves linked to the same source tensor tree, the target tensor path and source tensor path would form a cycle. Thus only the two uniform block assignments are correct. Their distance is \(2m\), so the two states are disconnected exactly when \(k<2m\).

The reduction above establishes worst-case PSPACE-hardness while respecting this same global switching-tree predicate. It supplies the intermediate-state argument needed to transfer unit-rewiring hardness to the move in the request.

## 10. Reproducible finite verification

The companion `Q15-verify.py` is a standalone Python 3 program using only the standard library. Run:

```bash
python3 Q15-verify.py
```

It constructs the actual binary formula forests, enumerates all atom-respecting matchings in 16 specified test cases, and checks the switching-tree predicate independently of the rigidity lemma. It groups switchings only when their retained formula edges induce the same partition of the literal vertices; contracting these formula trees preserves the subsequent axiom-edge tree test.

The cases use two or three source \(1\)-leaves, one or two source bottoms, and \(r\in\{1,2,3\}\). They include forests with no correct source linking and forests in which every jump assignment is correct. The program checks:

- correctness of the expanded matching if and only if it is uniform and its projected source linking is correct;
- the exact number of correct expanded matchings above each set of source states;
- soundness of gesture projection for budgets \(2r\) and \(2r+1\);
- lifting of every source step from every expanded state;
- connectivity with the projection fixed, and equality of projected reachability for every pair of correct expanded states.

The completed run checks **54,804 candidate matchings** and finds **zero correct nonuniform matchings**. Every stated check passes. These finite checks support the construction; Lemmas 1–2 and §7 prove it for all input sizes.

## Reference

**[HH16]** Willem Heijltjes and Robin Houston. *Proof equivalence in MLL is PSPACE-complete*. Logical Methods in Computer Science 12(1:2), 2016, pp. 1–34. [Article](https://lmcs.episciences.org/1625), [full text](https://lmcs.episciences.org/1625/pdf), [DOI](https://doi.org/10.2168/LMCS-12(1:2)2016). The imported hardness statement and its exact restrictions are identified in §3; the unit-free simulation and its correctness proof are given in §§4–8.
