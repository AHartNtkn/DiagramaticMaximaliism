# Q24: an effective upper bound on finite planar pin width

**Theorem.** Let \(d=|D|\ge2\) and \(r=\max(3,\max_{R\in\Gamma}\operatorname{arity}(R))\). If the disk boundary pin width is finite, then its sharp value \(p\) satisfies

\[
p\le H(d,r):=(r-1)^{3^d}.
\]

The proof below establishes an effective upper bound and a semidecision procedure that halts on every negative Q24 input. It does **not** establish a total decision procedure or the general implication from finite planar width to an ordinary near-unanimity polymorphism.

Notation: `d=|D|`, and `r=max(3,max{arity(R):R in Gamma})`. The maximum over an empty library is zero. For `d=1` the pin property is immediate, so assume `d>=2`.

Let P be the family of all relations on finitely many distinctly named terminals denoted by legal disk diagrams. Each membership assertion retains an actual plane diagram and its actual boundary order. Abstract renaming of terminal names is permitted; no claim is made that a relation has every boundary order. Internal vertices and relation-port orders are retained when taking subdiagrams.

## 1. Essential arity and a maximal relation

A tuple `a` is essential for an n-ary relation R if `a` is not in R, and for each coordinate i there is a tuple in R that differs from a only at i. Such a relation cannot be defined by a conjunction of relations on proper coordinate subsets. Conversely, a relation that is not the conjunction of its proper projections has such a tuple: take a tuple in all proper projections but outside R. We use this tuple characterization throughout.

P is closed under coordinate projections: terminate the unwanted terminals. Thus a uniform planar pin bound exists exactly when the essential arities in P are bounded. Indeed, an inclusion-minimal incompatible pin set on a nonempty terminal relation gives an essential tuple of its projection onto the pinned coordinates; conversely, an essential tuple gives a minimal incompatible full pin set. Empty relations do not affect this equivalence because initially unsatisfiable diagrams are excluded.

Assume now that the planar pin bound is finite. Let p be the largest essential arity in P. Equality gives p>=2. Every relation in P is p-decomposable. Otherwise choose a tuple outside it whose restrictions to all sets of at most p coordinates extend, and then choose an inclusion-minimal nonextending restriction. Its projection belongs to P and has essential arity greater than p.

Choose an essential p-ary R in P that is inclusion-maximal among essential p-ary relation tables on fixed terminal names x_1,...,x_p, considering **all actual cyclic boundary orders in which each table has some legal disk witness**. We do not restrict this maximality to the boundary order of one chosen witness. There are finitely many such relation tables, so this choice exists. R is nonempty. A diagram denoting R can be made connected: distinct connected subdiagrams with terminal sets would give a nontrivial Cartesian-product decomposition, contrary to essentiality; closed satisfiable subdiagrams can be removed.

We will repeatedly use the following projection lemma.

**Projection lemma.** Suppose S in P has m independent copies of the p terminal names, and its semantic diagonal satisfies

`S(x_1,...,x_p; ... ;x_1,...,x_p)=R(x_1,...,x_p)`.

Then a coordinate projection of S that retains exactly one copy of each x_i denotes R.

**Proof.** Duplicate an essential forbidden tuple a of R into all m blocks. It is outside S. Since S is p-decomposable, some projection to J of at most p positions rejects that duplicated tuple. Each coordinate-copy group must meet J: otherwise the one-coordinate repair of a for that group, duplicated in all blocks, would be a tuple of S agreeing with the rejected tuple on J. Hence J has exactly one position from each group. The corresponding p-ary projection T is planar, includes R, rejects a, and has every one-coordinate repair of a. It is therefore essential. Maximality of R gives T=R. The actual boundary order of T may differ from the previous diagram for R; that is allowed. QED.

## 2. An adjacent-terminal loop equation

Let T(u,v,z) belong to P, with the two distinguished terminals u,v adjacent in the actual cyclic list of all external terminals. Put

`C={a: exists z T(a,a,z)}`.

C is a planar unary relation: join the adjacent terminals by equality while retaining one equality branch as the output, and terminate z. The small join runs through the boundary interval with no other terminal. No reflection is used.

The assertion needed below is

`exists y T(y,y,z)`

` = exists y_0,...,y_d [ (AND_{i=0}^{d-1} T(y_i,y_{i+1},z)) AND (AND_{i=0}^d C(y_i)) ].`  (E)

The right side of (E) is only a semantic formula. Its repeated z names are not asserted to have a planar simultaneous wiring. The planar construction will instead use independent z blocks and apply the projection lemma.

Here is a proof of (E) from finite planar pin width. It adapts the combinatorics of Zhuk's Lemmas 8--10, but splits all repeated side-variable blocks and keeps every auxiliary constant as an exterior pin.

### 2.1. Nonstationary reachability produces large pin conflicts

Consider a two-distinguished-terminal disk diagram T(u,v,z), where u,v need only be cofacial, not adjacent. Permit a unary restriction C on the values of chain vertices. Such a restriction may be a one-root disk diagram with a fixed finite list of exterior helper pins. Suppose every a in C has some beta with T(a,a,beta), and fix alpha for z. Start A_0={a} subset C and let

`A_{i+1}={b in C: exists c in A_i T(c,b,alpha)}`.

If the A_i do not become constant, there are arbitrarily large j with `A_j` not a subset of `A_{j+1}`. Otherwise all sufficiently late inclusions would be increasing and hence stabilize in the finite set D.

Choose b in `A_j\A_{j+1}`. Make a chain of j+1 copies of T, with independent z blocks, endpoints pinned to a,b, and C restrictions on chain vertices. Pin all side blocks to alpha. This is inconsistent. A length-j frozen walk from a to b exists. At any of its j+1 vertices, insert a self-loop T(c,c,beta_c), obtaining a satisfying chain after changing just that one side block. Every helper pin is unchanged in all these repairs. Thus every incompatible subset of the full pin set must meet each of the j+1 disjoint side blocks. The underlying unpinned diagram is satisfiable because each repair is a completion.

The chain is planar with every side pin and helper pin exterior. Joining two disks through a single selected boundary terminal is a tree attachment; all remaining terminals remain on the boundary of a surrounding disk. Unary restriction diagrams attach through one root in an exterior sector.

### 2.2. A frozen symmetric edge with no frozen loop also produces large conflicts

Now assume T's distinguished terminals are adjacent. Suppose the frozen directed relation T(-,-,alpha), restricted to C, has no loops and has edges a->b and b->a. Every c in C still has a self-loop for some side assignment beta_c.

Define a diagram

`Q(u,v,U,V)=T(u,v,U) AND T(v,u,V)`

with U,V independent. It is planar: put the two copies around a two-edge cycle, using the empty boundary interval between their distinguished ports as the interior side. Both side blocks face the exterior. Its distinguished terminals need not be adjacent; that is harmless here. No reflection of T is required: the second formula assigns the name v to its first port and u to its second port, using a rotated copy.

The frozen relation of Q is a loopless undirected graph H on C with an edge. Start A_0={a} and A_{i+1}=N_H(A_i). All A_i are nonempty. If every consecutive pair is disjoint, the sequence cannot stabilize, so Section 2.1 applies to Q.

Otherwise take the first i with `A_i intersection A_{i+1}` nonempty. Then i>=1, `A_{i-1} intersection A_i` is empty, and A_{i-1} is nonempty. Hence A_i is a proper subset of C. A vertex c in the intersection has an H-neighbor b in A_i, so the restriction of H to A_i still has an edge. A_i has a one-root disk guard: an i-step Q-chain, **with a copy of the current C guard at every chain vertex**, the other endpoint pinned to a, and every side block pinned to alpha. The C guards are necessary because H is restricted to C. Every inherited helper pin is retained with its prescribed value and is exterior. Recurse on the strictly smaller set A_i, using the original adjacent-port T and this guard. The existence of self-loop repairs is inherited by subsets. Induction on |C| eventually reaches the preceding nonstationary case and produces arbitrarily large pin conflicts. This is a constructive induction; it never assumes that the entire planar closure after adjoining a pinned guard is bounded.

### 2.3. Any frozen directed cycle without a frozen loop produces large conflicts

Assume the frozen directed relation of adjacent-port T on C has a directed cycle and no loop. Let a lie on a cycle, and define A_i by frozen directed reachability from a. If A_i does not stabilize, Section 2.1 applies.

Otherwise a belongs to every sufficiently late A_i, because it belongs to A_i for all multiples of the cycle length, while the sequence is eventually constant. Hence there are closed frozen walks at a of every sufficiently large length. Let `2^h` be the smallest power of two that is a closed-walk length at some vertex of C. We have h>=1. Put s=2^(h-1). The s-step frozen transition relation has no loop, but a closed walk of length 2s gives a symmetric pair of transitions in it.

Realize that s-step relation by a serial chain of T diagrams with independent side blocks and C guards on its vertices. Serial composition preserves adjacency of its two endpoint terminals: all side blocks and guard branches can be placed along the same endpoint-to-endpoint boundary arc, leaving the other arc without terminals. This is a gluing of equally oriented disks, not a reflection. Any fixed guard-helper terminals are regarded as additional exterior side terminals with their prescribed pins; they are included in the frozen side assignment. Every c in C has a self-loop in the new relation by repeating T(c,c,beta_c), with all helper coordinates fixed to those same prescribed values. Apply Section 2.2 to this new adjacent-port diagram. All guard helpers are still exterior and remain fixed in every repair assignment.

### 2.4. Deduction of (E)

The left side implies the right by repeating the same y. If the right is true at alpha and the left false, the d-step frozen walk in C has d+1 vertices, hence a repeated vertex. It therefore has a directed cycle. There is no frozen loop anywhere in D, because the left side is false. Each c in C has a self-loop for some side assignment by definition of C. Section 2.3 gives arbitrarily large incompatible pin sets with no small incompatible subset, contradicting finite planar width. This proves (E).

## 3. Finite unary and binary enlargement; formula conventions

Let Gamma' consist of Gamma, equality relations of arities 1,2,3, and **all planar unary and binary relations**. There are at most `2^d+2^(d^2)` additional relation tables. Choose one legal disk witness for each table. This is an existence construction, not an assertion that these witnesses can be found with a known stopping bound. Every plane Gamma' diagram expands to a plane Gamma diagram by disk substitution. Thus its planar closure is still P. All arities in Gamma' are at most r.

Initially use a variable for each wire segment and retain the existing equality junctions as equality atoms. Subdivide any direct self-loop wire with a binary equality atom. Then every relation atom has pairwise distinct argument variables. The original free names x_1,...,x_p each appear in one relation argument and have a dangling wire ending at their separate degree-one boundary terminal.

For the combinatorial argument, use the ordinary pp incidence map: variable vertices may have arbitrary degree and represent free equality junctions. A temporary free variable is exposed by adding an uncounted dangling terminal wire in its outer-face sector. In particular the temporary cut variables u,v may have more than one relation incidence; they need not satisfy the once-used convention imposed on x_1,...,x_p. Such variable junctions have legal realizations by trees of degree-three equalities, but those trees are **not inserted as extra counted atoms while the union measure is used**. Each can be drawn in a small disk preserving the prescribed cyclic order of its incident wires. Quantification removes the exposed terminal wire; serial composition identifies the corresponding variable vertices. This distinction keeps the formula measure unchanged by purely physical equality-junction realization.

The transformations retain distinct arguments in every relation atom and retain one relation use of each original free name x_j. When x_j is projected out, its terminal wire is terminated and its name becomes existential; no other variable names are identified. Only after the final abstract incidence graph is a tree do we expand arbitrary-degree variable junctions into counted equality atoms, for the bounded-branching grammar in Section 5.

For a connected incidence graph, use Zhuk's unions: relation atoms are equivalent when they lie on a closed variable-simple alternating walk; relation atoms on that walk may repeat. A union U consists of the atoms in one equivalence class. One elementary description is useful here. In the ordinary block-cut tree of the incidence graph, contract every relation-vertex articulation together with its adjacent block nodes. The resulting clusters are the unions; different unions attach only through variable vertices. Adding nonarticulation variable vertices as leaves gives a tree whose nodes alternate between unions and variables. In particular, deleting any one variable from the incidence subgraph of a union leaves all its relation vertices connected.

For a union U and variable v incident to it, let K(U,v) be the set of free terminal names reached from U through v in this tree. These sets partition the p free names. Call U nontrivial when at least three of these sets are nonempty. Define `kappa(U)=max_v |K(U,v)|`.

### 3.1. The required cut edge is available on the outer face

**Outer-face lemma.** A nontrivial union U with at least two atoms has a cycle edge incident with the global outer face of the incidence embedding.

**Proof.** A union with at least two atoms has an ordinary graph cycle. Consider its cyclic graph blocks and choose an outermost one relative to the union's own embedding. A complementary branch attaches to U at one variable v, by the tree description above. If a cycle in that branch separates U's cyclic edges from the global outer face, it encloses all relation vertices of U: otherwise a connection between relation vertices after deletion of v would cross that cycle. Consequently every path from U to a boundary terminal must leave through v, so K(U,w) is empty for every w other than v. That makes U trivial. Thus no complementary branch can enclose U's cyclic graph blocks. At least one edge of an outermost cyclic block of U remains incident with the global outer face. Its variable endpoint is used by at least two atoms in U. QED.

The same reasoning can be phrased directly in the block-cut tree: a union hidden behind the boundary cycle of another union has only one branch leading to the external terminals.

### 3.2. A trivial union can be replaced planarly by a unary or binary atom

If U has at most two nonempty sets K(U,v), retain their distinct variables v_1,v_2 (or just v_1), and existentially quantify U together with all branches at the other variables. No free terminal belongs to the quantified branches. The retained variables are cofacial in this subdiagram: each has a path through its omitted branch to a boundary terminal, disjoint from the subdiagram except at that variable. The resulting unary or binary relation therefore belongs to Gamma'. Replacing this subformula by its unary or binary atom preserves the whole relation. It removes U's multiple atoms; no other union acquires a new cycle. If only one retained variable is needed, use a unary atom, not a binary atom with repeated arguments.

## 4. Normalization of the maximal essential relation

Let Phi be a connected plane formula for R satisfying the conventions above. Choose a nontrivial union U_0 with more than one atom, as specified by the measure below. By the outer-face lemma choose a cycle incidence edge (Psi,y) in U_0 on the global outer face. Since Psi has distinct argument variables, splitting this single incidence changes exactly one argument of Psi from y to u and changes every other use of y to v. Let T(u,v,x) be the resulting terminal relation.

Cutting a nonbridge outer-face edge merges the outer face with its other incident face. That other face had no original external terminal. Hence u,v are adjacent in the cyclic list of the newly cut diagram's external terminals. The diagonal closure `exists y T(y,y,x)` denotes R.

Let C(y)=`exists x T(y,y,x)`. It is a planar unary relation and therefore is an atom type in Gamma'. Apply equation (E). Make d serial copies of the cut diagram with independent x blocks and with C caps at all d+1 chain vertices. This is a legal plane diagram: adjacent-port serial composition leaves every side block exterior; unary caps attach in exterior sectors. The actual cyclic boundary order is retained. Equation (E) says that its semantic diagonal on the independent x blocks is R. Apply the projection lemma to retain exactly one copy of each free name x_j. The resulting plane formula Omega again denotes R, with each free name used once. Its boundary order is whatever the projection produced.

No internal constant relations were introduced here. All caps are unparameterized unary members of P. The constants used in Section 2 were exterior pins in a contradiction argument only.

### 4.1. A strictly decreasing combinatorial measure

For a union U let

`par(U)=2 + sum_{Psi in U}(arity(Psi)-1) - |Var(U)|`.

With distinct atom arguments this equals one plus the cyclomatic number of its connected incidence subgraph. Among nontrivial unions define:

* A: the maximum number of atoms;
* B: the maximum par among unions with A atoms;
* M: the unions attaining both A and B;
* C_0: the minimum kappa(U) over U in M;
* E: the number of U in M attaining C_0.

Choose U_0 in M with kappa(U_0)=C_0. The measure is the lexicographic tuple `(A,B,p-C_0,E)` in nonnegative integers. Stop the expansion stage once A=1, or there is no nontrivial union.

Here are the assertions proving strict decrease after the construction above.

1. A new union with more than one atom lies wholly in a single cut copy. The joins between copies and their unary caps pass through variable cutvertices, so they cannot create a union spanning two copies. Each new union consists of a subset of atoms from one old union. In the selected U_0, either that subset is proper or the same atom set has one more distinct variable after the cut; in the latter case par falls by one. Every other old union retains its par if its whole atom set survives as a new union.

2. An old trivial union cannot acquire a nontrivial descendant. For an old union U different from U_0, let t be its variable toward U_0 in the tree of unions. Since U_0 is nontrivial, the branch through t already has a free terminal name. Thus for an old trivial U, t is one of its at most two active variables. Terminals assigned to other copies are moved into that same t-facing branch, while terminals retained in this copy stay within their previous branches. No third active variable is created. Unary caps are also trivial.

3. For U in M different from U_0, the branch toward U_0 is a largest branch: `|K(U,t)|=kappa(U)`. Otherwise take a largest branch at some other variable. Since U has at least three active branches, the sum of all branch sizes except the t-branch is strictly larger than kappa(U). All these names lie in one branch of U_0 toward U, so kappa(U_0)>kappa(U), contradicting the minimizing choice of U_0.

4. Every nontrivial descendant U_i of such a U has kappa at least kappa(U). All old names from K(U,t), irrespective of which copy retains each name, lie in the descendant's branch toward the serial chain. If U has two nontrivial descendants in different copies, then each also receives in that chain-facing branch a name from a non-chain-facing branch of the other descendant. That name was not in old K(U,t). Thus every such descendant has kappa strictly greater than kappa(U) when there is more than one nontrivial descendant.

If A or B decreases, the lexicographic measure decreases. If both stay equal, all new maximizing unions descend from old members of M other than U_0. Assertions 3--4 show that their minimum kappa cannot decrease. If it increases, p-C_0 decreases. If it stays equal, each old minimizing union other than U_0 supplies at most one new minimizing union, and U_0 supplies none. Thus E strictly decreases.

This proves strict descent in a well-founded lexicographic order. The argument is the content of Zhuk's Lemmas 17--24 and Theorem 8, but the proof above uses only the explicit tree-of-unions combinatorics and the already-justified plane expansion; it does not assume finite essential arity in the unrestricted pp closure.

Eventually all nontrivial unions are single atoms. Replace every remaining trivial union with more than one atom by Section 3.2. Each replacement reduces the number of multi-atom unions and creates none. The final incidence graph is a tree: an ordinary incidence cycle would use at least two relation atoms, because every atom has distinct argument variables. Such atoms would belong to the same union. The final formula still denotes R, all its atom types belong to Gamma', and their arities are at most r.

## 5. The finite weighted tree grammar

Expand high-degree variable vertices in this final tree into trees of equality atoms of arity at most three. This preserves both the relation and the tree property. A rooted tree can now be viewed as relation vertices joined by wires, with pins or free terminations at the leaves. To obtain a free root terminal if necessary, insert an equality3 atom into one wire and add an unpinned root branch. All relation arities are still at most r.

The states are pairs `(S,C)` of disjoint subsets of D. There are exactly `N=3^d` such pairs. Their meaning is:

* S is the exact set of feasible root values with the subtree's current pins;
* for every pin of the subtree, deleting that one pin produces some feasible root value in C;
* S and C are disjoint.

C is the set allowed by the exterior of that subtree in a global conflict, but the grammar is defined algebraically for all disjoint pairs.

The terminal rules are:

* a pin a: state `({a},C)` with `C` nonempty and `a` not in C, weight 1;
* a free termination: state `(D,emptyset)`, weight 0.

For an s-ary relation A, choose a parent port i and child exact sets S_j for j other than i. Define

`S={a_i: exists (a_1,...,a_s) in A with a_j in S_j for all j != i}`.

For any C disjoint from S, define each child context

`C_j={a_j: exists (a_1,...,a_s) in A with a_i in C and a_l in S_l for all l != i,j}`.

Include the production from state `(S,C)` to the s-1 child states `(S_j,C_j)`. Every child pair is disjoint: otherwise the witnessing row would yield a value in S intersection C. Arity-one atoms give zero-child productions of weight zero. All nonterminal rules add weight zero. States or productions lacking a derivation simply contribute no trees.

Induction on a derivation proves the stated meaning of a state. Conversely, compute exact feasible sets in a rooted tree and its exterior contexts to obtain a derivation whenever each individual pin deletion restores compatibility with the exterior. Thus positive-weight derivations at root state `(emptyset,D)` are exactly minimal incompatible pin sets in initially satisfiable trees. Initial satisfiability follows because deleting any one pin gives a completion. The grammar has at most r-1 children per rule.

Every tree over Gamma' expands to a legal disk Gamma diagram, so all accepting positive weights are at most p. The essential tuple of the normalized R gives an accepting weight p. Choose an accepting derivation of maximum weight p and, among those, one with the fewest nodes.

No state repeats along a root-to-leaf path. If a repeated-state context has positive total pin weight away from the continuing path, iterating that context produces unbounded accepting weights, contradiction. If that total weight is zero, replacing the upper derivation by the lower one preserves the root state and weight and reduces node count, also contradiction. Therefore every branch has at most N states. A tree of branching at most r-1 and depth at most N has at most `(r-1)^N` leaves. Since only pinned leaves carry weight one,

`p <= H(d,r) := (r-1)^(3^d)`.

## 6. Precise algorithmic consequence and limitation

The normalization and tree-grammar proofs give that every finite planar pin width is at most H(d,r). This proves a semidecision procedure for **negative** instances: enumerate finite legal disk diagrams and terminal pin assignments, compute their finite solution sets, and halt once a minimal incompatible pin assignment with more than H(d,r) pins is found. Unbounded width guarantees such a witness; finite width excludes it by the theorem.

It does not prove a total decision procedure. The finite enlargement by all planar unary and binary relations was not computed with a stopping criterion. No finite certificate for the absence of all conflicts larger than H is supplied. The ordinary NU test certifies some positive instances, but a general implication from finite planar width to NU has not been established here.

## Source correspondence

Zhuk, *The existence of a near-unanimity function is decidable*, arXiv:1108.1671. [Primary preprint](https://arxiv.org/pdf/1108.1671).

* Section 2 above replaces Lemmas 8--11 and Theorem 7: the unrestricted-finiteness hypothesis and the use of singleton relations are replaced by explicitly planar unbounded conflict constructions with exterior helper pins.
* The projection lemma replaces Lemma 7 using only maximal essential arity inside P.
* Sections 3--4 replace Section 7 / Theorem 8. Unrestricted unary and binary pp relations are replaced by planar ones, with cofaciality proved for each collapsed subdiagram. The lexicographic termination proof is given explicitly rather than imported with the original hypotheses.
* Section 5 replaces the later chain-extraction bound by a finite tree grammar.
