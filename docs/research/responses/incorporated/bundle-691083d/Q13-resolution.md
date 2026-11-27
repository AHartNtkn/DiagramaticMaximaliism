# Q13 — Coherent lifting of edits across partial views

## Result

The finite problem has a complete classification. Over each connected display component, the states must admit a partition into admissible sections, and the partition must be invariant under the subgroup preserving that component. Equivalently, the projection must admit an equivariant product decomposition whose constant-label transitions satisfy every supplied relation.

This condition is equivalent to a finite exact-cover problem formed from group orbits of admissible sections. It gives an effective construction of every solution and an effective obstruction when no solution exists. For the explicit input encoding in the question, deciding existence is **NP-complete**, even with trivial symmetry, three states per display, and an allowed perfect matching on every edge.

All classification statements and reductions below are proved here. References [1–3] supply the established terminology for lenses and coverings and the NP-completeness of graph 3-colorability.

## 1. Definitions and the structural criterion

Write

\[
v=(v_i)_i:S\longrightarrow D\subseteq\prod_i V_i,
\qquad S_d=v^{-1}(\{d\}).
\]

Every fibre is nonempty because \(D=\operatorname{im}(v)\). A path is a finite sequence of adjacent displays; repeated vertices and edges are permitted. The empty path at \(d\) acts as \(\mathrm{id}_{S_d}\). Function composition is written in the usual order: \(f\circ g\) applies \(g\) first.

For a connected component \(C\subseteq D\), put

\[
S_C=v^{-1}(C),\qquad H_C=\{g\in G:gC=C\}.
\]

An **admissible section** over \(C\) is a function \(\sigma:C\to S_C\) such that

\[
v(\sigma(d))=d,
\qquad
(\sigma(d),\sigma(e))\in R_{de}
\quad\text{for every oriented edge }d\to e\text{ in }C.
\tag{1}
\]

Let \(\mathcal A_C\) be the finite set of these sections. Its definition uses only the supplied fibres and relations. The group \(H_C\) acts on it by

\[
(h\sigma)(d)=h\bigl(\sigma(h^{-1}d)\bigr).
\tag{2}
\]

Preservation of the observation, graph, and relations makes (2) an action on \(\mathcal A_C\).

### Theorem 1 — Complete structural classification

The following conditions are equivalent.

1. The input admits updates satisfying admissibility, reverse undoing, path independence, and \(G\)-equivariance.
2. For one representative \(C\) from each \(G\)-orbit of connected display components, there is an \(H_C\)-invariant subset \(Q_C\subseteq\mathcal A_C\) such that, for every \(d\in C\), evaluation is a bijection:

   \[
   \operatorname{ev}_d:Q_C\longrightarrow S_d,
   \qquad \sigma\longmapsto\sigma(d).
   \tag{3}
   \]

3. For each such representative \(C\), there is a finite \(H_C\)-set \(K_C\) and bijections \(b_d:K_C\to S_d\) satisfying

   \[
   b_{hd}(hk)=h\,b_d(k),
   \tag{4}
   \]

   \[
   (b_d(k),b_e(k))\in R_{de}
   \quad(d\to e\text{ an edge}).
   \tag{5}
   \]

Condition (3) says that the sets \(\sigma(C)\), for \(\sigma\in Q_C\), partition \(S_C\), with exactly one state from each fibre in every part. Equivalently, there is an \(H_C\)-invariant equivalence relation \(\sim\) on \(S_C\) such that each equivalence class maps bijectively to \(C\) under \(v\), and related states over adjacent displays form an allowed pair.

Condition (4) says precisely that

\[
\Phi_C:C\times K_C\overset{\cong}{\longrightarrow}S_C,
\qquad \Phi_C(d,k)=b_d(k)
\tag{6}
\]

is a bijection over \(C\) that is equivariant for the diagonal action \(h(d,k)=(hd,hk)\). The action on \(K_C\) is allowed to be nontrivial. Requiring every label to be fixed would impose an extra condition absent from the question.

### Proof: updates imply the partition

Suppose a solution has been chosen. For any \(d,e\in C\), let \(T_{de}:S_d\to S_e\) be the update along any path from \(d\) to \(e\). Path independence makes this well-defined, and gives

\[
T_{dd}=\mathrm{id},\qquad
T_{ef}\circ T_{de}=T_{df},\qquad
T_{ed}=T_{de}^{-1}.
\tag{7}
\]

For \(s\in S_d\), define

\[
\sigma_s(e)=T_{de}(s).
\tag{8}
\]

If \(e\to f\) is an edge, then \(\sigma_s(f)=U_{ef}(\sigma_s(e))\), so \(\sigma_s\) is admissible. Every state belongs to such a section because \(\sigma_s(d)=s\).

If two sections obtained this way agree at some display \(e\), their values at every \(f\) agree after applying \(T_{ef}\). Thus distinct sections have disjoint images. Evaluation at every display is therefore bijective.

Equivariance on elementary updates implies equivariance on their composites:

\[
T_{gd,ge}(gs)=gT_{de}(s).
\tag{9}
\]

Equation (9) sends \(\sigma_s\) to \(\sigma_{gs}\) under (2). Hence the section partition over \(C\) is \(H_C\)-invariant.

### Proof: the partition constructs the updates

Suppose (3) holds. For \(s\in S_d\), let \(\sigma_s\) be the unique section in \(Q_C\) with \(\sigma_s(d)=s\). Define

\[
U_{de}(s)=\sigma_s(e).
\tag{10}
\]

Admissibility follows from (1). Each update preserves the chosen section, so reverse traversal restores the state, and every path from \(d\) to \(e\) has exactly the value (10). This includes every closed path and the empty path.

Because \(hQ_C=Q_C\), the unique selected section through \(hs\) is \(h\sigma_s\). Evaluating at \(he\) proves equivariance under \(H_C\).

To extend to another component \(gC\), define

\[
Q_{gC}=gQ_C.
\tag{11}
\]

This does not depend on the chosen transporter: if \(g_1C=g_2C\), then \(g_2^{-1}g_1\in H_C\), so \(g_1Q_C=g_2Q_C\). Equation (11) makes the resulting updates equivariant under all of \(G\). Different component orbits can be solved independently.

### Proof of the product formulation

Given (3), take \(K_C=Q_C\) with action (2), and set \(b_d(\sigma)=\sigma(d)\). Equations (4) and (5) follow directly.

Conversely, from (4)–(5), each \(k\in K_C\) defines \(\sigma_k(d)=b_d(k)\). These sections satisfy (3) and form an invariant set. In these coordinates the updates are

\[
\boxed{U_{de}=b_e\circ b_d^{-1}.}
\tag{12}
\]

For a path \(d_0,\ldots,d_m\), cancellation gives

\[
U_{d_{m-1}d_m}\circ\cdots\circ U_{d_0d_1}
=b_{d_m}\circ b_{d_0}^{-1}.
\tag{13}
\]

This proves every implication. The constructions between updates and section partitions are inverse, so the criterion classifies all solutions, not merely existence. Different names for the labels in \(K_C\) do not change the updates.

## 2. Exact cover: an effective construction or obstruction

Fix a representative \(C\), and write \(H=H_C\). Compute \(\mathcal A_C\) by selecting one state from each fibre and checking (1). Compute its \(H\)-orbits.

For a section orbit \(O\subseteq\mathcal A_C\) and a state \(s\in S_C\), define the integer

\[
a_{sO}=\bigl|\{\sigma\in O:\sigma(v(s))=s\}\bigr|.
\tag{14}
\]

### Theorem 2 — Explicit finite criterion

The required updates exist if and only if, for every representative \(C\), the following system has a solution:

\[
\boxed{
x_O\in\{0,1\},\qquad
\sum_{O\in\mathcal A_C/H}a_{sO}x_O=1
\quad\text{for every }s\in S_C.
}
\tag{15}
\]

**Proof.** An invariant subset of sections is exactly a union of whole section orbits. The equation for \(s\) says that precisely one selected section uses that state. Thus (15) is exactly the partition condition (3), expressed in data computed from the input. Theorem 1 applies.

A useful equivalent form uses ordinary exact cover:

1. Discard every orbit \(O\) for which \(a_{sO}>1\) for some \(s\). Such an orbit has two distinct sections agreeing at a display, and therefore cannot be selected.
2. For every remaining orbit, form

   \[
   B_O=\bigcup_{\sigma\in O}\sigma(C).
   \tag{16}
   \]

3. Find a subfamily of these indexed sets \(B_O\) that partitions \(S_C\).

The sections in any retained orbit are pairwise disjoint. Therefore an exact cover by (16) produces the required \(Q_C\) by taking the union of the selected section orbits. Formula (10) then gives the actual update table. Two distinct section orbits with the same union (16) remain separate choices; either may yield a solution.

### A terminating procedure for negative instances

An unequal fibre-size pair in one connected component is already an obstruction. Otherwise construct (15), or the sets (16), and solve exact cover by the following finite search.

At a node with uncovered state set \(A\), choose \(s\in A\). For each indexed \(B_O\) satisfying \(s\in B_O\subseteq A\), create a child with uncovered set \(A\setminus B_O\). An empty uncovered set is success. A nonempty set with no possible child is failure. Each branch strictly decreases \(|A|\), and every exact cover must use one of the listed choices covering \(s\). The search is therefore terminating and complete.

If every branch fails, the computed section-orbit list and the finite failure tree give an effective obstruction. A verifier can regenerate the complete section-orbit list and check that every compatible child is present at each failed node. This obstruction can be exponentially large. Section enumeration and exact cover are not claimed to take polynomial time.

The NP-completeness proof in §5 also explains why a general promise of polynomial-size, polynomially verifiable negative certificates would imply \(\mathrm{NP}=\mathrm{coNP}\): it would put this NP-complete language in coNP.

## 3. Unconstrained fibres, trees, and the role of symmetry

### 3.1 Complete relations and trivial symmetry

Suppose \(G=\{1\}\) and \(R_{de}=S_d\times S_e\) on every edge. A solution exists **if and only if the fibre sizes are constant on each connected display component**.

Necessity follows because each edge update is a bijection, and every pair of vertices in a connected component is joined by a path. For sufficiency, choose a set \(K_C\) of that common cardinality and arbitrary bijections \(b_d:K_C\to S_d\). All edge pairs in (5) are allowed, so (12) gives a solution.

Different connected components may have different cardinalities. An isolated display imposes no editing condition.

### 3.2 Arbitrary relations on a forest, with trivial symmetry

In this case, an allowed perfect matching on every edge suffices. Choose those matchings and use the inverse matching in the reverse direction. Root each tree and let \(b_d\) be transport from the root along its unique simple path. For every tree edge, the chosen update equals \(b_e b_d^{-1}\). Equation (13) proves path independence, including walks with repeated edges.

Thus, with trivial symmetry, the additional obstruction beyond separate edge matchings first requires a cycle. With symmetry imposed, a single edge can already fail; see §4.3.

### 3.3 Complete relations with symmetry

There is also an exact formulation of the unconstrained symmetric case. Write

\[
H_d=\{h\in H_C:hd=d\}.
\]

A solution over \(C\) exists if and only if there is one finite \(H_C\)-set \(K_C\) such that

\[
K_C\!\downarrow_{H_d}\ \cong\ S_d
\quad\text{as }H_d\text{-sets}
\tag{17}
\]

for one representative \(d\) of each \(H_C\)-orbit on \(C\). Here the downward arrow means restriction of the group action to the named subgroup.

Necessity is (4) restricted to the stabilizer of \(d\). Conversely, choose the isomorphisms \(b_d\) at the display representatives and extend by

\[
b_{hd}(k)=h\,b_d(h^{-1}k).
\tag{18}
\]

If \(h_1d=h_2d\), then \(h_2^{-1}h_1\in H_d\), and the chosen \(H_d\)-equivariance makes the two values in (18) equal. Equation (4) follows. Complete relations make (5) automatic.

Consequently, equal sizes alone do not suffice with symmetry. Even isomorphic actions of equal display stabilizers need not extend to the required action of \(H_C\), as the four-state example below shows.

## 4. Explicit obstructions

### 4.1 Equal sizes and edge matchings do not suffice on a cycle

Let the display graph be the triangle \(a,b,c\), with

\[
S_d=\{(d,0),(d,1)\},\qquad G=\{1\}.
\]

Allow only the following pairs:

| Edge | Allowed change of bit |
|---|---|
| \(a\leftrightarrow b\) | \(i\mapsto i\) |
| \(b\leftrightarrow c\) | \(i\mapsto i\) |
| \(c\leftrightarrow a\) | \(i\mapsto1-i\) |

Every edge relation is itself the graph of a bijection, so an allowed perfect matching exists and is unique on every edge. Nevertheless, the closed walk

\[
a\to b\to c\to a
\]

sends \((a,i)\) to \((a,1-i)\), whereas the empty path fixes it. No coherent updates exist. This is forced nontrivial monodromy, rather than a failure to find an individual edge matching.

### 4.2 Even extending every state to a section is insufficient

Again take a triangle with two states per display and trivial symmetry. On every edge allow the bit pairs

\[
\{(0,0),(0,1),(1,0)\}.
\tag{19}
\]

Each edge admits the perfect matching that exchanges the bits. The admissible sections, written as their three bit values, are exactly

\[
000,\quad100,\quad010,\quad001.
\]

Every state appears in at least one of these sections. A partition would require two sections with opposite bits at each display. But the coordinatewise complement of each listed section has at least two 1s and is inadmissible. Therefore no section partition exists. This separates mere existence of enough individually supported states from the simultaneous exact-cover requirement.

### 4.3 Symmetry can obstruct a lift on a single edge

Take

\[
S=\mathbb Z/4\mathbb Z,\qquad
D=\mathbb Z/2\mathbb Z,\qquad
v(s)=s\bmod2.
\]

There is one edge between the two displays. The fibres are \(S_0=\{0,2\}\) and \(S_1=\{1,3\}\), and all cross-fibre pairs are allowed.

Without symmetry, choose

\[
U_{01}(0)=1,\quad U_{01}(2)=3,\qquad U_{10}=U_{01}^{-1}.
\]

These are coherent because the display graph is a tree.

Now let \(G=\mathbb Z/4\mathbb Z\) act by translation on states and, after reduction modulo 2, on displays. These actions preserve all supplied data.

If an equivariant coherent lift existed, its partition would have exactly two sections. Let \(q\) be the permutation of those sections induced by translation by 1. Every permutation of a two-element set has \(q^2=\mathrm{id}\).

But translation by 2 fixes display 0 and exchanges its states 0 and 2. Evaluation at display 0 is a bijection from the two selected sections to \(\{0,2\}\), and is equivariant under translation by 2. Therefore translation by 2 must exchange the sections, contradicting \(q^2=\mathrm{id}\).

Thus the unsymmetrized instance has coherent updates and the symmetric instance has none. Both display stabilizers are the same subgroup \(\{0,2\}\), and their actions on the two fibres are isomorphic. The obstruction is extending those actions to a two-element \(G\)-set as required by (17).

## 5. Decision complexity for the explicit encoding

### Theorem 3

Deciding whether a supplied finite instance admits a solution is **NP-complete** under polynomial-time many-one reductions. Hardness already holds with one view, trivial symmetry, three states per display, and exactly two allowed perfect matchings on every edge.

### 5.1 Membership in NP

First reject unequal fibre sizes within a connected component. Let the common size on \(C\) be \(n_C\). A certificate gives one bijection

\[
\ell_d:S_d\longrightarrow\{0,\ldots,n_C-1\}
\tag{20}
\]

for each display. These tables need \(O(|S|\log|S|)\) bits. Check bijectivity and the following two conditions.

**Edge constraints.** For every edge \(d\to e\) and every label \(j\), require

\[
(\ell_d^{-1}(j),\ell_e^{-1}(j))\in R_{de}.
\tag{21}
\]

**Symmetry constraints.** For every \(g\in G\) and connected component \(C\), require that

\[
q_{g,d}=\ell_{gd}\circ g|_{S_d}\circ\ell_d^{-1}
\tag{22}
\]

is independent of \(d\in C\). The equalities \(n_{gC}=n_C\) follow from the supplied action, so the domains and codomains in (22) agree.

These are polynomially many table checks. With relation membership tables available, their number is bounded by a constant multiple of

\[
|S|+\sum_{\{d,e\}\in E}|S_d|+|G|\,|S|,
\]

in addition to reading the input and preparing the tables. In particular, no list of paths is checked.

Set \(U_{de}=\ell_e^{-1}\ell_d\). Equation (21) gives admissibility, and cancellation gives reversibility and all path equalities. Writing the common value of (22) as \(q_{g,C}\), one has

\[
\ell_{ge}(gU_{de}(s))
=q_{g,C}(\ell_e(U_{de}(s)))
=q_{g,C}(\ell_d(s))
=\ell_{gd}(gs),
\]

which proves \(gU_{de}(s)=U_{gd,ge}(gs)\). Conversely, label the section partition of any solution; equations (21)–(22) hold. Thus the certificate is sound and complete.

The explicit listing of group elements matters here: checking every supplied group action is polynomial in this input encoding.

### 5.2 NP-hardness

Reduce from graph 3-colorability, which is NP-complete [2, Theorem 2.1]. Given a nonempty finite simple graph \(F=(D,E)\), make one view and define

\[
S=D\times\mathbb Z/3\mathbb Z,
\qquad v(d,a)=d,
\qquad G=\{1\}.
\]

For each edge, set

\[
R_{de}=\{((d,a),(e,b)):a\ne b\}.
\tag{23}
\]

This construction has three states per vertex and six allowed pairs per oriented edge, so its size is linear in the graph size. The two allowed perfect matchings on every edge are the shifts \(a\mapsto a+1\) and \(a\mapsto a-1\).

If \(c:D\to\mathbb Z/3\mathbb Z\) is a proper coloring, define

\[
b_d(j)=(d,c(d)+j).
\]

For every edge \(d\to e\), the values \(c(d)+j\) and \(c(e)+j\) differ. Thus (5) holds, and the induced updates are explicitly

\[
U_{de}(d,a)=(e,a+c(e)-c(d)).
\tag{24}
\]

All arithmetic in (24) is modulo 3. Its sums telescope along paths, giving coherence.

Conversely, a coherent solution supplies a section over each connected component. Choose one of its sections in each component and read the second coordinate of its state at every display. Equation (23) makes this a proper 3-coloring of \(F\).

Therefore \(F\) is 3-colorable exactly when the constructed instance has a solution. Combined with §5.1, this gives matching upper and lower bounds; there is no complexity gap for the stated encoding.

### 5.3 Sharp threshold for fibres of size at most two

For completeness, the restricted problem in which every fibre has at most two states is polynomial-time decidable, including arbitrary explicitly supplied symmetries and relations.

After rejecting unequal sizes in one connected component, handle singleton fibres by checking their unique candidate edge pairs. For every two-state fibre choose an indexing \(S_d\cong\mathbb F_2\). A fibre labelling has the form

\[
\ell_d(b)=b+z_d,\qquad z_d\in\mathbb F_2.
\]

Define

\[
A_{de}=\{a\in\mathbb F_2:(b,b+a)\in R_{de}\text{ for both }b\in\mathbb F_2\}.
\]

Edge admissibility is exactly \(z_d+z_e\in A_{de}\). This is either impossible, unrestricted, or one linear equation over \(\mathbb F_2\).

Write the supplied action between indexed fibres as

\[
g(d,b)=(gd,b+t_{g,d}),\qquad t_{g,d}\in\mathbb F_2.
\]

Introduce a variable \(r_{g,C}\) for each \(g,C\). Condition (22) is exactly

\[
z_d+z_{gd}+t_{g,d}=r_{g,C}\quad(d\in C).
\tag{25}
\]

All constraints are linear and can be solved by Gaussian elimination. No extra group multiplication equations are needed: the permutations in (22) are induced from the supplied group action. Thus polynomial-time solvability for size at most two and NP-completeness already at size three give an exact fibre-size threshold, subject to the usual distinction between P and NP.

## 6. Comparison with lens laws

Fix a connected display component \(C\). Define

\[
\operatorname{get}=v|_{S_C},\qquad
\operatorname{put}:S_C\times C\to S_C,\qquad
\operatorname{put}(s,e)=T_{v(s),e}(s).
\tag{26}
\]

The three laws are

| Law | Equation |
|---|---|
| GetPut | \(\operatorname{put}(s,\operatorname{get}(s))=s\) |
| PutGet | \(\operatorname{get}(\operatorname{put}(s,e))=e\) |
| PutPut | \(\operatorname{put}(\operatorname{put}(s,e),f)=\operatorname{put}(s,f)\) |

Foster et al. call lenses satisfying the first two laws well-behaved; adding PutPut gives very well-behaved lenses [1, §3, pp. 6–7]. Their partial-function laws specialize to these equalities because (26) is total.

For our updates, GetPut follows from the empty path, PutGet from the target fibre, and PutPut from concatenation and path independence.

Conversely, suppose a total put on \(S_C\times C\) satisfies these laws. Set \(U_{de}(s)=\operatorname{put}(s,e)\) on each edge. PutPut collapses any nonempty edit sequence to the put of its last display. GetPut handles empty paths and closed paths. In particular,

\[
\operatorname{put}(\operatorname{put}(s,e),v(s))
=\operatorname{put}(s,v(s))=s,
\]

so reverse edits undo each other. The extra conditions needed to solve the present problem are exactly

\[
(s,\operatorname{put}(s,e))\in R_{de}
\quad\text{on elementary edges},
\tag{27}
\]

and

\[
\operatorname{put}(gs,ge)=g\operatorname{put}(s,e).
\tag{28}
\]

Equation (28) compares the corresponding componentwise puts if \(g\) moves \(C\). No put between unrelated connected components is required.

The first two lens laws alone do not prevent drift, even if every elementary update is reversible. In §4.1, define put between distinct displays by the stated edge map and put to the current display by the identity. GetPut, PutGet, and edge reversibility hold, but

\[
\operatorname{put}(\operatorname{put}((a,0),b),c)=(c,0),
\qquad
\operatorname{put}((a,0),c)=(c,1).
\]

Thus PutPut fails. It is the third lens law that enforces the required global path independence; relations and equivariance impose the separate restrictions (27)–(28).

## 7. Comparison with graph coverings

Fix a connected display component \(C\) and a root \(r\in C\). Choose an allowed perfect matching on every edge and use inverse matchings for reverse edits. Choose one orientation of each base edge. For each such edge \(a:d\to e\) and each \(s\in S_d\), create a distinct lifted edge indexed by \((a,s)\), from \(s\) to \(U_{de}(s)\). Retain the two edge incidences and the base-edge index, including when loops or parallel edges are permitted. Projection by \(v\) maps the edge incidences at each state bijectively to the edge incidences at its display. Hence this is a graph covering. The construction uses selected allowed pairs; the graph of all allowed pairs need not itself be a covering.

Unique path lifting for a covering fixes a starting state and a specified base path, and gives one lifted path [3, §1.3]. It does not assert that two distinct paths with the same endpoints lift to the same final state.

Every closed walk at \(r\) induces a permutation of \(S_r\). Reversing an edge cancels its update, so these permutations define the monodromy action of the graph’s fundamental group. The following conditions are equivalent over the fixed connected component \(C\):

1. All paths with the same endpoints induce the same update.
2. Every closed walk acts as the identity on its starting fibre.
3. Every closed walk at one chosen root acts as the identity on its root fibre.
4. The covering over \(C\) is a disjoint union of copies of the display graph, each projecting isomorphically to it.

For \(1\Rightarrow2\), compare a closed walk with the empty path. For \(2\Rightarrow1\), follow a path \(p\) and then reverse another path \(q\) with the same endpoints. The resulting identity says \(U_q^{-1}U_p=\mathrm{id}\). Conditions 2 and 3 are equivalent by transporting to and from the root. The section-partition construction in Theorem 1 proves \(1\Leftrightarrow4\).

There is a finite check for a given family of matchings. Choose a spanning tree and let \(b_d:S_r\to S_d\) be transport along its root-to-\(d\) path. The tree edges automatically satisfy

\[
U_{de}=b_e b_d^{-1}.
\]

Require the same equality on every remaining edge. These checks are equivalent to trivial monodromy, since then every edge has the form (12). The issue classified as NP-complete is choosing suitable matchings from the allowed relations, not verifying a proposed choice.

Equivariance means that the supplied \(G\)-action acts by automorphisms of this chosen covering, covering its given action on displays. When monodromy is trivial, the action may permute its copies of the base graph. The product formulation (6) records exactly that permutation action. The example in §4.3 has no such equivariant trivial covering despite having unconstrained ordinary trivial coverings.

## 8. Boundary cases and all views

If the graph convention permits a self-loop at \(d\), comparison with the empty path forces its update to be \(\mathrm{id}_{S_d}\). Therefore every diagonal pair \((s,s)\) must be allowed by its relation. Equations (1), (15), and (21) already impose this. Separately indexed parallel edges must induce equal maps because they are paths with the same endpoints; equivalently, intersect their allowed relations. None of the arguments requires a faithful group action.

An isolated display has the unique partition into singleton states, and that partition is invariant under every action preserving the display. Components exchanged by the group are handled by (11), including isolated displays.

Finally, every update lands in the prescribed joint fibre:

\[
U_{de}(s)\in S_e
\quad\Longrightarrow\quad
v_i(U_{de}(s))=e_i\text{ for every }i.
\]

Reading all views from the resulting state therefore gives the target joint display. No independent update choices for the separate views are needed.

## 9. Requested obligations

| Requested item | Resolution |
|---|---|
| Structural necessary-and-sufficient condition for every finite input | Theorem 1: invariant admissible section partitions, equivalently constrained equivariant products |
| Effective construction or obstruction | Theorem 2: section-orbit exact cover, update extraction, finite failure certificate |
| Explicit-input decision complexity | Theorem 3: NP-complete, with a polynomial verifier and a graph 3-coloring reduction |
| Unconstrained case with trivial symmetry | Equal fibre sizes on each connected component, §3.1 |
| Are equal sizes and edge perfect matchings sufficient on cycles? | No; the forced triangle in §4.1 |
| Are sections through every individual state sufficient? | No; the exact-cover obstruction in §4.2 |
| Coherent before symmetry but impossible afterward | Four states, one edge, complete relations, and a \(C_4\)-action, §4.3 |
| Lens comparison | Componentwise total very well-behaved lenses; PutPut gives global coherence, §6 |
| Covering comparison | Reversibility gives path lifting; trivial monodromy gives endpoint independence, §7 |
| Constraints and multiple views | Relations enforce allowed state transitions; the joint fibre guarantees every view’s output, §§1, 6, 8 |

## References

1. J. Nathan Foster, Michael B. Greenwald, Jonathan T. Moore, Benjamin C. Pierce, and Alan Schmitt. *Combinators for Bidirectional Tree Transformations: A Linguistic Approach to the View-Update Problem*. ACM Transactions on Programming Languages and Systems 29(3), Article 17, 2007. [DOI](https://doi.org/10.1145/1232420.1232424). [Author manuscript](https://www.cis.upenn.edu/~bcpierce/papers/lenses-toplas-final.pdf), §3, pp. 6–7; also the product characterization discussed in §10.
2. Michael R. Garey, David S. Johnson, and Larry Stockmeyer. *Some Simplified NP-Complete Graph Problems*. Theoretical Computer Science 1(3), 237–267, 1976. [DOI](https://doi.org/10.1016/0304-3975(76)90059-1). [Paper](https://www.acs.uwinnipeg.ca/ychen2/journalpapers/Garey-Johnson-2maxsat.pdf), Theorem 2.1.
3. Allen Hatcher. *Algebraic Topology*. [Author’s Chapter 1](https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf), §1.3, especially the path-lifting discussion following Proposition 1.30, and §1.A for graphs and covering graphs.
