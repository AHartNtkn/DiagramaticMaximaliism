# Q122 resolution: discovering coherent views from source overlaps

## 1. Result

The requested construction exists in an explicit finite fragment. Its inputs are source adjacency tables and attachment maps, together with the strength of the transport task and a tariff. It derives the local mark supports, their restricted incidences, the admissible mark correspondences, and a minimum-cost coherent system. No local diagram, auxiliary identification, or compatibility table is input.

The principal theorem applies to an arbitrary finite tree of finite graph contexts with injective, induced overlap attachments. It is uniform in both the number and size of the contexts. A second uniform construction handles overlapping event-order observations and decides whether they have a common history. The two constructions deliberately have different source semantics: an unspecified graph pair is free; a history must satisfy transitivity and strictness.

The separating controls have these exact outcomes:

| Specification and task | Result |
|---|---|
| Twisted two-context control, Boolean adjacency only | Both five-mark local optima remain usable: 10 local records altogether. |
| Same source, transport every nonempty restricted mark | Both local minima cannot be retained. The exact optimum is 9 marks per context: 18 local records, with 8 matched overlap marks. |
| Untwisted attachment of the same two source tables | The exact coherent optimum is 5 marks per context: 10 local records. |
| Central clique with one outer vertex per central pair; retain the one-mark central family and discard singleton restrictions | The full view needs exactly \(1+2\binom m2\) marks. |
| Same central requirement, but retain every nonempty restriction | No such mark system exists, at any cost. The underlying graph still exists. |
| Three pair readings \(a<b,b<c,c<a\) | All singleton overlaps agree; there is no common strict history. |
| Fresh repeated-trace example in §8 | Six local records minimize mark count; seven local records minimize the declared incidence-and-correspondence storage cost. |

These are proved below and checked by the accompanying **Q122-reproduction.zip**. The results concern the specified source semantics, display language, and tariff. They do not identify a newly generated explanatory mark with a previously unobserved physical entity or assert that one tariff expresses every design preference.

## 2. What must be specified, and what is derived

### 2.1 Source semantics and truth domains

A source specification supplies:

1. Finite local domains and their original relation, operation, or observation tables.
2. The original attachments, restrictions, projections, or relations between those domains.
3. The query domain at each overlap. A Boolean value is supplied only where the relevant relation is observed or implied by the declared source laws.
4. The requested transport: a Boolean answer, a set of possible witnesses, a selected witness, or an editable selected source state.
5. The admissible display language and costs. This includes whether singleton mark restrictions disappear, whether record identities must survive, and whether a hidden witness may be retained.
6. The class of permitted common source realizations. A promise that one exists is optional; it is not inferred from pairwise agreement.

For the graph theorem, the common source realizations are all simple graphs on the quotient of the local vertex sets that agree with every observed pair. All pairs within each local graph have Boolean values, including nonedges. A pair never observed together in a context remains unspecified. For the history theorem, common realizations are total orders extending every selected local precedence constraint. These choices make the extension question effective without supplying a completed global scene.

For a finite nonempty family \(\mathcal W\) of compatible source realizations, a Boolean question \(q\) has the derived answer

\[
\operatorname{answer}(q,\mathcal W)=
\begin{cases}
\mathsf{true},&\forall w\in\mathcal W:q(w)=1,\\
\mathsf{false},&\forall w\in\mathcal W:q(w)=0,\\
\mathsf{unknown},&\exists w,w'\in\mathcal W:q(w)\ne q(w').
\end{cases}
\]

If \(\mathcal W=\varnothing\), the result is **inconsistent selections**, not a collection of vacuously true answers. The history executable follows this convention.

### 2.2 Forgetting and the exact descent criterion

Let \(p:X\to Y\) be a supplied finite translation and let \(h:X\to A\) be a requested reading. The target can answer that reading exactly if and only if

\[
\ker p\subseteq\ker h.
\tag{1}
\]

Indeed, a function \(\bar h:p[X]\to A\) with \(h=\bar h\circ p\) forces equal answers on every fiber of \(p\). Conversely, fiber constancy makes \(\bar h(p(x))=h(x)\) well-defined. Failure is certified by two states \(x,x'\) with equal projected state but different readings.

When (1) fails, the exact possibility-valued answer is

\[
H(y)=\{h(x):p(x)=y\}.
\tag{2}
\]

A selected actual source state requires a retained state record or a reference to one. A member sampled from \(p^{-1}(y)\) is only a possible source. In particular, exact source resumption requires distinguishing every member of a nontrivial fiber. Merely giving those members equal visible labels cannot accomplish that task.

The same test applies to an edit \(f:X\rightharpoonup X'\): retain its definedness, and, on the defined states, require \(\ker p\subseteq\ker(p'\circ f)\). Otherwise the same visible state permits different edit outcomes, or the edit is enabled at one source state and disabled at another. The required refusal certificate is the corresponding pair of source states. An actual edit after a lossy translation must act on a retained original, use a supplied authorized lift relation, or return all authorized successors. An arbitrary representative does not preserve an exact selected-state task.

For a finite network of deterministic source maps, the least sufficient task quotient is also derivable. Start with the partition by the promised local readings and repeatedly split each block by the blocks reached under every outgoing map, treating undefinedness as a separate answer. Each strict refinement increases the number of blocks, so refinement terminates. At termination every reading and transition descends. Every other partition supporting those readings and transitions refines the result, by induction over the refinement steps. This gives the coarsest sufficient quotient. When two source composites are equal, their induced composites on this quotient are equal. A separating pair and a finite route are available whenever an attempted coarser partition fails.

For a relation \(R\subseteq X\times Y\), transport of possibilities is its relational image. Relational composition uses the same intermediate state in both adjacent relations; an existence query may then existentially eliminate it. A selected-execution task must retain the required witnesses and initial-source correlation. Exact identity transport requires a designated witness, not just nonempty relational images. None of these statements assumes the local domains have the same type.

This finite descent machinery is background for choosing task strength. The new source-specific construction below derives the auxiliary marks and restrictions to which such machinery can be applied.

## 3. A structural construction from graph sources

### 3.1 Source tree and its validation

Let \(T\) be a finite tree. At node \(i\), the input is a finite simple graph

\[
G_i=(V_i,E_i).
\]

An edge \(ij\) supplies a finite overlap \(O_{ij}\) and injections

\[
j_{ij,i}:O_{ij}\hookrightarrow V_i,
\qquad
j_{ij,j}:O_{ij}\hookrightarrow V_j.
\]

The induced adjacency values on the two images must agree. Source identifiers are opaque and scoped to their context: matching strings do not identify vertices. Only the supplied attachment equalities identify them.

Form \(U\), the quotient of \(\coprod_iV_i\) by those equalities. Check that each \(V_i\to U\) is injective, adjacent intersections are the declared overlaps, and the contexts containing any fixed quotient vertex form a connected subtree. These properties follow for an ordinary tree of injective attachments; checking them also prevents accidental additional identifications.

If a pair in \(U\) receives conflicting observed adjacency values, report that pair and its two observations. Otherwise a common graph exists: use every observed positive pair and no unobserved pair. If \(u\) unordered pairs are unobserved, there are exactly \(2^u\) compatible graph completions, since their values are independently free in this source class. This source check precedes any display optimization.

### 3.2 Display language and the forced restriction

A local mark family consists of a finite set of **distinct records** \(M_i\) and a support function

\[
s_i:M_i\longrightarrow\mathcal P(V_i).
\]

Different records may have equal supports. The reader uses

\[
uv\in E_i
\quad\Longleftrightarrow\quad
u\ne v\ \land\ \exists a\in M_i:\{u,v\}\subseteq s_i(a).
\tag{3}
\]

Thus every support must be a clique, and the selected supports must cover every edge. This equivalence is immediate in both directions and is the familiar graph intersection/edge-clique-cover interpretation [1]. It is not a claim that all graphical languages have this form.

For a source attachment \(j:O\hookrightarrow V_i\), the restricted incidence predicate is forced to be \(1_{s_i(a)}\circ j\). Its support is therefore

\[
\operatorname{tr}_{ij,i}(a)=j^{-1}(s_i(a)).
\tag{4}
\]

Equation (4) derives the auxiliary restriction from the source attachment. There is no independent choice of a mark compatibility table.

Fix a visibility threshold \(r\in\{1,2\}\):

- \(r=1\): retain every nonempty support and every nonempty overlap trace.
- \(r=2\): display only supports and traces of cardinality at least two; singleton restrictions are forgotten.

An overlap correspondence is a bijection between all exposed mark records that preserves their exact trace supports. It exists precisely when the **multisets** of exposed supports agree. For each support \(S\), both sides must have the same number of distinct records restricting to \(S\).

Equality of trace supports establishes compatible incidence. It does not show that two independently chosen auxiliary records were already one original entity. If \(S\) has multiplicity \(k\), there are \(k!\) support-preserving bijections between those two record sets before further constraints are imposed. A particular bijection is a selected part of the design; retaining all such bijections records the unresolved choice.

Boolean adjacency transport is weaker: it checks only the induced source adjacency values. It can discard marks entirely.

### 3.3 Derive one possible global mark before choosing local displays

Enumerate every clique of each input graph, including nonmaximal cliques and, when \(r=1\), singletons. A possible transported mark is specified by a support \(C_i\) in some contexts and absence in the others, subject to three source-computable conditions:

1. The active contexts form a nonempty connected subtree of \(T\).
2. On each edge joining two active contexts, their traces are equal and have size at least \(r\).
3. On an edge leaving the active subtree, the trace from its active endpoint has size below \(r\).

Call this finite assignment a **mark thread**. Here the term denotes exactly the specified family of local supports and the indicated connected identity relation. Equal empty traces do not connect two records.

Every local edge whose endpoints lie in \(C_i\) is an obligation covered by that thread. The reconstruction theorem uses the complete thread set, including threads that cover no edge. During positive-cost optimization, discard a zero-edge thread only when the task has no separate requirement to retain it. This does not discard singleton restrictions of a thread that covers edges elsewhere.

If context \(i\) has \(c_i\) eligible cliques, there are at most

\[
\prod_i(1+c_i)-1
\tag{5}
\]

assignments to inspect. The implementation generates them recursively from their highest active context and the required traces, avoiding incompatible products. The theorem does not claim that unrestricted enumeration is polynomial.

### 3.4 The reconstruction theorem

**Theorem 1 — source-derived coherent marks.** For the validated source tree and threshold \(r\in\{1,2\}\), coherent local mark families with trace-preserving overlap bijections are, up to renaming auxiliary records, finite multisets of the derived mark threads. A selected family is adequate exactly when its threads cover every local edge.

Every thread has a global support \(K\subseteq U\). Its displayed restriction at context \(i\) is exactly \(K\cap V_i\) when that set has cardinality at least \(r\), and is absent otherwise. Consequently every adequate thread family induces a common graph completion by the global common-mark rule. Unobserved adjacency in that completion is a **chosen extension**, not an answer entailed by the source tables.

**Proof.** First suppose coherent local families and bijections have been chosen. Make a graph with one vertex for each tagged local record \((i,a)\) and one edge for each matched pair. A connected equivalence class cannot have two records in the same context. Otherwise a simple path between them projects to a closed walk in the context tree. Every such walk has a consecutive edge reversal. Because the correspondence is a bijection, that reversal returns to the same local record, contradicting simplicity. Thus each equivalence class has at most one record per context and projects to a connected subtree.

Internal traces are exposed and equal. At a boundary edge, an exposed trace would have a matched record on the other side, contradicting the boundary. Each equivalence class is therefore one of the generated threads.

For a thread, let \(K\) be the union in \(U\) of its chosen supports. Suppose an active context \(i\) contains a vertex \(x\in K\). Some active context \(j\) supports \(x\). Running intersection puts \(x\) in every context and attachment on the path from \(j\) to \(i\). Trace equality propagates its membership along that path, so \(x\in C_i\). Hence \(C_i=K\cap V_i\).

If \(i\) is inactive, the path from the active subtree to \(i\) crosses one boundary edge. Every member of \(K\cap V_i\) must belong to the support trace at that boundary, by running intersection and the preceding propagation argument. That trace has size below \(r\); so \(|K\cap V_i|<r\).

Conversely, instantiate one distinct record for every active context of each selected thread, and match the records prescribed by that thread. The internal and boundary conditions make these precisely the required exposed-record bijections. Distinct threads can yield equal local supports; they still yield distinct records. This reconstructs all the coherent data up to auxiliary renaming.

Local soundness and edge coverage give (3). For global soundness on an observed pair, if a global support includes its two endpoints, its restriction to that context has size at least two. Since \(r\le2\), the thread is active there and its support is a clique. Therefore no observed nonedge becomes an edge. Every observed positive pair is covered. This proves the common graph completion claim. ∎

The restriction to \(r\le2\) matters: hiding a two-vertex restriction could hide an observed nonedge under the global common-mark rule. The theorem also does not identify unrelated private marks across an empty or invisible overlap. Such an identification requires additional chosen identity data and a corresponding extension of the policy.

### 3.5 Exact optimization, obstruction, and an unconditional baseline

Let \(\mathcal T\) be the derived finite thread set and \(Q=\{(i,e):e\in E_i\}\). For each thread \(t\), derive its covered obligations \(A_t\subseteq Q\), its active contexts, and its cost \(w_t>0\). Introduce \(z_t\in\{0,1\}\). Solve

\[
\begin{aligned}
\min\;&\sum_{t\in\mathcal T}w_tz_t,\\
\text{subject to }&\sum_{t:q\in A_t}z_t\ge1 &&(q\in Q),\\
&\sum_{t:\,i\text{ active in }t}z_t\le b_i &&\text{for each imposed local cap }b_i.
\end{aligned}
\tag{6}
\]

Every term and constraint in (6) has been derived from source tables and attachments. Selecting a clique at one context, extending it across an overlap, and deciding its possible identities elsewhere all precede the covering optimization. This is more than joining a supplied list of finished pictures.

**Corollary 1.** Equation (6) gives the exact minimum and a necessary-and-sufficient feasibility criterion for the stated language and caps.

**Proof.** Theorem 1 decomposes any feasible design into threads. Two identical threads provide duplicate copies of every covered edge and every transported incidence; deleting one preserves all coverage and upper bounds and reduces cost. Thus Boolean thread selection loses no optimum. Conversely, each feasible selection in (6) reconstructs a coherent display. ∎

An optimum is irredundant. Each selected thread has an edge obligation covered by no other selected thread; otherwise it could be deleted. Assign such an obligation to each thread. The assignment is injective, so at most \(|Q|\) threads are needed. In fact the number of distinct observed positive pairs in \(U\) suffices, because Theorem 1 makes coverage of a pair consistent across every context observing it.

Without restrictive local caps, every consistent graph source has an admissible design: take one global support \(\{u,v\}\) per distinct observed positive pair. At threshold one, its active contexts are the union of the two vertex subtrees; that union is connected because the pair is observed somewhere. At threshold two, they are the intersection of those subtrees. Their restrictions are therefore generated threads.

This proves the failure distinction. Contradictory original pair values obstruct a source graph. Failure of (6) under caps obstructs the chosen representation policy. To retain each local optimum, independently derive its minimum clique-cover number \(k_i\) and impose \(b_i=k_i\); no finished optimum needs to be supplied.

The executable exact recurrence chooses an uncovered obligation, branches over its derived covering threads, and memoizes the remaining problem. Each branch covers a new obligation, so it terminates. Any adequate family must use at least one branch candidate, proving completeness. Safe column domination is used only when returning one optimum; `--all-optima` disables it and enumerates all minimizing thread sets. All arithmetic in the reproducer is exact integer or rational arithmetic.

### 3.6 A bounded-local-size algorithm and symmetry

For tariffs that decompose into local and overlap terms, there is also a direct dynamic program over the context tree. This includes the linear tariffs in §5, using \(G=L-A\); it excludes arbitrary thread-dependent prices whose evaluation needs more than the separator profile. Let \(q\) be the derived bound on global marks. Enumerate local multisets of at most \(q\) clique supports. There are at most \(\binom{q+c_i}{c_i}\) before edge-coverage filtering. For each adjacent overlap, compute the multiset of exposed traces. Root the tree, group each child’s solutions by this profile, and minimize the sum of the local cost, edge cost, and child costs. Backpointers reconstruct a solution and chosen trace bijections. The profile is sufficient because these are the only constraints and tariff terms coupling those subtrees.

For fixed maximum local vertex count, \(c_i\) is bounded and \(q\) is polynomial in the number of contexts. When the local and edge tariff evaluations are polynomial-time—as they are for the linear tariffs in §5—this gives a polynomial algorithm in that number, with an exponent depending on the local vertex bound. It is not a fixed-parameter or unrestricted polynomial claim. This dynamic program is proved here; the shipped implementation uses thread generation and exact covering.

Source relabeling transports cliques, traces, threads, obligations and costs bijectively. Therefore the full family of optima is equivariant. A deterministic intrinsic choice requires an optimum class fixed by every relevant source automorphism. Returning the first labeled optimum, as the default executable does, is an explicitly recorded tie-breaking convention. It is not evidence that the source singled out that optimum.

## 4. Navigation, witness identity, and route failures

The matched local records of a thread have one identity. Along an attachment, visible mark transport is a partial bijection. For two walks in the source tree with the same endpoints, **if the selected record can be transported along both walks**, both results are the same local record. Cancel consecutive edge reversals: each correspondence followed by its inverse fixes the record. The remaining simple path is unique.

The domain qualification is essential. A detour may cross an overlap where the selected mark has an invisible trace, even though the reduced route is defined. The correct result is “not visible in this context.” Retaining a hidden global mark ID can preserve the selection through such a detour, but requires the relevant identity table or retained reference and its cost. It is not free visible transport.

On a general cyclic attachment graph, equal trace multisets are insufficient. Give each of three contexts two distinct records with the same support. Use the identity matching on two edges and a transposition on the third. Every edge preserves support, but a circuit exchanges the records. The source route can be the identity while the promised auxiliary distinction changes. A checker detects this by taking the equivalence relation generated by the matches: it identifies two distinct records of one context. The reproducer’s independent verifier checks this kind of identity collapse. The tree synthesis theorem is not applied to cyclic inputs.

For source restrictions themselves, inverse image is strictly compositional:

\[
(j\circ k)^{-1}(C)=k^{-1}(j^{-1}(C)).
\tag{7}
\]

Deleting supports below the threshold is compatible with further restriction, because restriction cannot increase cardinality. Thus nested source restrictions with the same composite preserve the promised visible incidence. Reverse navigation through a forgetting map is a different relation: \(p^{-1}(p(x))\) need not be \(\{x\}\). Equation (1), an actual retained witness, or explicit possibilities determine which conclusion is justified.

## 5. Costs that can change the answer

Write

\[
L=\sum_i|M_i|,\quad
I=\sum_{i,a}|s_i(a)|,\quad
A=\sum_{ij}\#\{\text{matched record pairs on }ij\},\quad
G=\#\{\text{global mark identities}\}.
\]

Since every mark identity traces a tree,

\[
G=L-A.
\tag{8}
\]

Let \(J\) be the sum of the cardinalities of all matched support traces. The number of distinct global mark–vertex incidences is

\[
I_{\mathrm{global}}=I-J.
\tag{9}
\]

For each fixed global mark and vertex, the active contexts displaying that membership form a connected subtree; counting its vertices minus edges proves (9).

The reproducer supports nonnegative integer tariffs on \((L,G,I,2A)\), requiring a positive price for every candidate thread. Rational tariffs can be scaled to integers. The controls’ stated mark counts use \(L\), or explicitly the full-context count with the central family fixed. They are not assertions about minimum serialized byte length.

A second concrete tariff uses a sparse runtime layout:

- Each local mark row stores its local ID, support length, and one vertex reference per support member: \(2L+I\) words.
- Each stored correspondence pair stores two local IDs: \(2A\) words.
- Source vertex labels, attachment maps and outer-array lengths are charged separately as fixed input-dependent data.

The variable storage cost is therefore

\[
S=2L+I+2A.
\tag{10}
\]

The fixed word charge for the explicit runtime layout is

\[
F=2+3|T|+\sum_i|V_i|+4|E(T)|+3\sum_{ij\in E(T)}|O_{ij}|.
\tag{10a}
\]

There are two top-level array lengths. Each context stores its ID and its vertex- and mark-array lengths. Each link stores two endpoint IDs and two array lengths. An overlap row stores its overlap ID and the two endpoint vertex references. Thus \(F+S\) charges this layout’s complete data-word storage. An identifier is one bounded-index word in this model; serialized UTF-8 bytes and glyph geometry are not being equated to word count.

`runtime_payload` removes proof metadata and produces these local rows and correspondence lists. Given a reference to the current context, the adjacency reader counts its endpoint equality comparison, mark-array length, support-list reads, and returned witness ID. The navigation reader also charges its outer search for the requested source link, its array lengths, and its mark-pair scan. Neither reader consults the source adjacency table or a hidden edge-answer array. Query inputs and fixed interpreter instructions are explicit interface/code costs, independent of the selected family. Exhaustive query checks compare reader results with the original tables.

The full JSON certificate additionally records global IDs and global supports for verification. Those fields are not silently included in (10). If they are retained for hidden-witness navigation, the declared layout additionally needs \(2G+I_{\mathrm{global}}\) words for a global-ID/length/support table and \(L\) local-to-global references. A held current reference has its own constant storage. If an entire source history is retained, its sequence or reference to a stored sequence must also be charged.

Storing every alternative is a different resource choice from retaining one optimum. It needs the alternative descriptions, or a compact constraint/search description together with the work needed to recover an alternative. Regenerating correspondences instead of storing them trades their table cost for generation and lookup work. None of those resources is free by default.

## 6. The symmetry and unique-optimum controls

### 6.1 The two local graph families

Write \(T(n)\) for the graph on the two-element subsets of an \(n\)-element set, with adjacency for intersecting pairs. These labels are used only in the proof. The executable receives shuffled opaque vertex IDs.

A pairwise-intersecting family of two-element subsets either has a common element or has at most three members. To see this, start with \(\{a,b\},\{a,c\}\). A member omitting \(a\) must be \(\{b,c\}\), and no fourth distinct pair meets all three. Consequently the four-vertex cliques of \(T(5)\) are exactly its five stars. Each covers six edges. Since \(T(5)\) has 30 edges, five marks are necessary, and equality requires all five stars. The optimum is unique up to mark renaming.

The six-vertex overlap \(T(4)\) has 12 edges and maximum clique size three. Its eight triangles are four stars and four triples of pairs from a three-element subset. A four-mark cover must cover every edge exactly once. Make a graph on the eight triangle supports, joining triangles that share an overlap edge. It is the connected bipartite graph \(K_{4,4}\) minus a perfect matching. Selecting exactly one endpoint of every edge forces one entire bipartition class. Thus there are **exactly two** four-mark minima.

Pair complementation on the four-element set preserves overlap adjacency and exchanges those minima. The unique large-context optimum restricts to the star class. Attaching the other large context by complementation forces the other class. Their support multisets differ, so no support-preserving bijection identifies their retained marks.

Nothing in this discovery needs the hidden five-element set. Enumerating four-vertex cliques from each input table finds the five forced marks. Each original vertex belongs to exactly two of them; this incidence reconstructs the pair interpretation up to renaming. Enumerating the overlap triangles and their common-edge relation finds both four-mark alternatives. The supplied source attachments then decide which restriction each large context forces.

### 6.2 What adjacency alone permits

For Boolean adjacency, retain both local five-mark optima. Every overlap pair has the same truth value under both source attachments. An edge may select its witness on each side, but this is an edge-indexed correspondence, not transport of an unqualified mark. One star mark has three different opposite-side witnesses depending on which of its three overlap edges is selected.

The designer may therefore keep the local minima, show both overlap alternatives, or retain a hidden source selection while changing the visible explanation. It must not label a one-to-many edge-conditioned relation as an incidence-preserving identity of marks.

### 6.3 Exact coherent price for the twisted attachment

Under the literal threshold-one policy, the exact least cost is

\[
\boxed{L=9+9=18.}
\tag{11}
\]

Use all eight overlap triangles as interface supports. Extend each in either large context by every private vertex adjacent to all its vertices. One side obtains a four-vertex star and the other a triangle. Add the private four-vertex clique in each context as its ninth mark. The two trace families are the same eight distinct triangles; their correspondence is forced by support equality.

Here is a lower bound that permits singleton traces and repeated records. For any nonempty overlap clique \(R\), all eligible private vertices form a clique. Therefore there is a unique greatest extension of \(R\) on each side. Replacing a mark by this extension preserves its trace and cannot lose edge coverage. After saturation, repeated identical traces give duplicate extensions on both sides and can be deleted at positive mark price. This normalization is justified for this source family; it is not a general license to merge equal restricted supports.

View the overlap as the octahedral graph. There are eight triangle faces, 12 edges and six vertices. Its eight faces correspond to the eight private vertices across the two large contexts. There are 24 cross edges between overlap and private vertices. A greatest extension of a face, edge, or singleton trace covers respectively \(3,4,4\) cross-edge obligations and \(3,1,0\) overlap-edge obligations.

Suppose an interface uses \(a\) faces, \(b\) edges and \(c\) singletons, with \(n=a+b+c\le7\). Coverage requires

\[
3a+b\ge12,\qquad 3a+4b+4c\ge24.
\tag{12}
\]

These inequalities force \(n=7\) and \(a\in\{3,4\}\).

If \(a=4\), all 24 available cross-edge cover contributions must be distinct. A selected edge trace cannot border a selected face, since it would duplicate two obligations. A selected singleton cannot belong to a selected face. With no singleton, an unselected triangular face would have to cover its three vertex obligations exactly once using edge traces, each contributing two; this is impossible. With a singleton at vertex \(v\), all four faces incident to \(v\) are unselected. Its four incident overlap edges then require four edge traces, but \(b+c=3\).

If \(a=3\), then \(b+c=4\), \(c\le1\), and only one duplicated cross obligation is possible. Again no selected edge can border a selected face. With no singleton, each of the five unselected faces forces a duplicate. With one singleton at \(v\), let \(k\) selected faces meet \(v\). They contribute \(k\) duplicates, and the \(1+k\) unselected faces not meeting \(v\) each force another. Thus at least \(1+2k\) duplicates occur, forcing \(k=0\). The four overlap edges at \(v\) then require four edge traces, while \(b=3\). Hence eight interface records are necessary.

Saturate any empty-trace mark to the private four-vertex clique; this also preserves its trace and only improves coverage. If a large context then has no empty-trace mark, each of its six private edges requires the greatest extension of a different singleton trace. Those six singletons cover no overlap edge, requiring at least four additional interface marks. That context would use at least ten records. Otherwise it needs at least eight interface records and one private mark. Thus each side needs at least nine, proving (11).

The independent checker derives the 26 nonempty overlap cliques and their greatest extensions from the shuffled source tables, then rejects all \(\binom{26}{7}=657{,}800\) seven-support choices by exact bit masks. It also checks the eight-triangle construction and the forced-singleton argument. It does not call the generic optimizer or read the generating key.

The 18-record solution has ten transported global identities: eight matched marks and two distinct private marks. Identifying the private marks across their empty overlap would be an additional latent choice and is excluded by the stated connected-identity policy. If a separate overlap pane is also charged, its eight records must be added: 26 instead of 18.

Changing only the right attachment to the untwisted one makes the two forced star trace families equal. The independent lower bound of ten local records is then attained. This isolates the effect of source attachment from the local adjacency tables.

### 6.4 Central clique and outer pairs: the exact price and full frontier

Let \(C\) be a clique on \(m\ge3\) vertices and let \(N=\binom m2\). For each central pair \(e=\{u,v\}\), add a vertex \(o_e\) adjacent only to \(u,v\). No clique can use two outer vertices. At least one mark per outer vertex is therefore necessary. At equality, its single mark must cover both spokes, forcing support \(\{o_e,u,v\}\). These \(N\) triangles cover every central edge too, proving the unique full-graph optimum. The central graph has the unique one-mark optimum \(\{C\}\).

At threshold two, retaining that central family excludes every outer triangle: its trace is a proper pair subset of \(C\). Each outer vertex then needs two spoke marks, whose singleton traces disappear. The full central mark remains necessary. Thus

\[
\boxed{\text{full count}=1+2N.}
\tag{13}
\]

At threshold one, those singleton traces do not disappear. Every spoke requires a mark with a nonempty proper central trace, which cannot match the sole central mark. There is no extension at any cost. This is representation-policy failure, not source inconsistency.

The entire threshold-two Pareto frontier can be derived. Suppose the central family has \(p\) pair supports and \(r\) supports of size at least three. Saturate each pair support by its unique associated outer vertex. Larger supports have no outer extension. Every other outer vertex requires two spokes. Thus the minimum full count compatible with this normalized central family is

\[
\text{full}=2N-p+r,\qquad \text{center}=p+r.
\tag{14}
\]

Duplicate central supports cannot improve a Pareto point: an additional copy saves no new spokes and may be deleted with its matched full record. With \(k<N\) central marks, at least one support is larger than a pair. Equation (14) gives \(\text{full}\ge2N+2-k\), attained by \(C\) and any \(k-1\) pair supports. At \(k=N\), all pair supports attain full count \(N\). Therefore the complete frontier is

\[
\boxed{\{(2N+2-k,k):1\le k<N\}\ \cup\ \{(N,N)\}.}
\tag{15}
\]

For positive full-view and central-view prices \(\alpha,\beta\), only the endpoints can minimize. The all-pair design wins below

\[
\frac\beta\alpha=\frac{N+1}{N-1},
\tag{16}
\]

the one-central-mark design wins above it, and precisely those endpoints tie at equality. For the interior points the cost is \(\alpha(2N+2)+(\beta-\alpha)k\); comparing its better endpoint with \(\alpha N+\beta N\) proves the claim.

For \(m=3\), the frontier is \((7,1),(6,2),(3,3)\). For \(m=4\), it is \((13,1),(12,2),(11,3),(10,4),(9,5),(6,6)\). Keeping the cheapest full view may therefore mean accepting a more expensive central view. Boolean adjacency alone permits the independent counts \((N,1)\).

The supplied central inclusion suffices to recognize this unbounded family: check central completeness, outer independence, two central neighbors per outer vertex, and exactly one outer vertex for each central pair. Equations (13)–(16) then derive the designs and price of coherence directly from the source.

## 7. Compatible local readings and actual histories

Let local views describe named events, either by a selected total order or by a finite set of strict precedence constraints. Attachments identify event identities. Build a directed graph \(D\) by taking the union of the required precedence edges. Adjacent pairs suffice to encode a supplied total order.

**Theorem 2 — history extension.** The selected local readings have a common total history if and only if \(D\) is acyclic. When acyclic, the compatible histories are exactly its linear extensions.

**Proof.** A strict total order cannot realize a directed cycle. Conversely, a finite acyclic directed graph has a vertex with no predecessor; otherwise following predecessors repeats a vertex and gives a cycle. Select such a vertex, delete it, and repeat. The resulting total order satisfies every source precedence edge and therefore every local total order or partial constraint. ∎

The three readings \(a<b,b<c,c<a\) agree on their singleton overlaps and give a directed cycle. This is failure of the selected source readings to have a common history. Changing a diagram, keeping an auxiliary witness, or paying for more marks cannot repair it without changing a source selection or the strict-history semantics.

For an acyclic input, \(a<b\) is forced precisely when \(D\) has a path from \(a\) to \(b\). If neither direction has a path, adding either orientation preserves acyclicity, so both orders extend to complete histories. This proves the unknown answers, rather than inferring them from the absence of a displayed edge.

Exact counting uses subsets of already chosen events. Initialize \(F(\varnothing)=1\). For each subset \(S\) and each unchosen event \(x\) whose predecessors lie in \(S\), perform

\[
F(S\cup\{x\})\mathrel{+}=F(S).
\tag{17}
\]

Every legal prefix has one preceding prefix and last event, so (17) counts each history exactly once. There are at most \(2^n\) subsets and at most \(n\) transitions per subset. Arbitrary-size integers retain the exact count. A directed cycle is a compact impossibility certificate; a count above one certifies ambiguity; a concrete valid sequence certifies one selected history. They are different outputs.

The executable accepts three typed local descriptions: a list enumerating an event order, a bijective rank function from an event domain to consecutive integer positions, or a binary precedence relation. It derives consecutive precedence constraints from either a list or a rank function. Thus the supplied local data can be functions, ordered sequences, or relations, rather than a uniform list of finished pictures. It also distinguishes equality of known Boolean answers from compatibility of two partial orders on their intersection. Two partial orders can have no already-opposite forced pair yet jointly form a longer cycle.

In `two_extensions`, the only constraints are \(u9<u4\) and \(u1<u4\). The two histories are

\[
[u9,u1,u4],\qquad [u1,u9,u4].
\]

The post-discovery retention control selects the second. Both histories have the same supplied local projections. The default sample is the first, but the program reports a two-element projection fiber and refuses to call the sample a recovery of the retained history. Keeping the actual sequence restores the second exactly.

The source-only `inputs/histories.json` supplies no global history. `run_all.py` first derives all discovery results, then reads the separate `inputs/history_retentions.json` to exercise selected-witness retention. It asserts that adding or removing each such selection leaves every discovery field unchanged. The optional `selected_history` API field is therefore a retention request, not a restriction used to discover the compatible history family.

Restriction of a retained history is filtering by event membership. Two successive filters equal filtering by the composite inclusion; hence source-equivalent restriction routes return the same selected order. Discarding the original and choosing a new linear extension is not the inverse operation. A set of histories suffices for possibility queries; a chosen actual history requires retention of that history or its identity.

The additional four-event cycle fixture has compatible pairwise overlaps and no history. Two independent ordered pairs have six histories. A mixed-encoding four-event chain has exactly one. These provide both negative and positive tests beyond the supplied three-cycle control.

For a precise heterogeneous forgetting example, `heterogeneous_rank` supplies the list \([a,b,c]\) in one context and the rank function \(\rho(d)=0,\rho(b)=1\) on \(\{b,d\}\) in another. Their overlap is the event \(b\). The first restricts to the singleton list \([b]\); the second restricts to the normalized rank function \(b\mapsto0\). In general rank restriction is

\[
\rho_A(x)=|\{y\in A:\rho(y)<\rho(x)\}|\quad(x\in A).
\tag{17a}
\]

Interpreting a list as its rank function commutes with these restrictions, and \((\rho_A)_B=\rho_B\) for \(B\subseteq A\). The proof is that both functions count exactly the members of \(B\) preceding the given event; the corresponding list fact is composition of filtering. The executable checks these equalities over every four-event order and nested subsets. The derived union constraints are \(a<b<c\) and \(d<b\), with exactly two histories, \([a,d,b,c]\) and \([d,a,b,c]\). Both project to the supplied list and rank function. Retaining the latter history is extra witness information, not recoverable from those two projections. The adapters and exact fibers are executable; this example does not assume a supplied bijection between complete local subjects or a completed common history.

## 8. Fresh specification: repeated traces and correspondence costs

Take a central context with the edge \(xy\). The left context has vertices \(x,y,a,b\) and edges

\[
xy,xa,ya,xb,yb,
\]

with \(ab\) a nonedge. The right uses \(c,d\) in place of \(a,b\). Both attachments are the central edge. Use threshold two. The source tables and attachments are in `inputs/duplicate_traces.json`.

Each leaf has a unique two-mark minimum: its two triangles. The center has a unique one-mark minimum. The independent total is therefore five records. The leaf trace multiset is \([\{x,y\},\{x,y\}]\), whereas the central minimum has only one record. Keeping all three local minima is impossible.

There are exactly 17 source-derived threads. Nine are active in all three contexts, with global support

\[
\{x,y\}\cup L\cup R,
\qquad L\in\{\varnothing,\{a\},\{b\}\},\quad
R\in\{\varnothing,\{c\},\{d\}\}.
\]

The remaining eight are single-context spoke-edge marks. An optimum for summed local records uses six records and two global identities. There are exactly two optimum thread families:

\[
\begin{aligned}
&\{\{x,y,a,c\},\{x,y,b,d\}\},\\
&\{\{x,y,a,d\},\{x,y,b,c\}\}.
\end{aligned}
\tag{18}
\]

Each has two distinct central records with the identical support \(\{x,y\}\). Collapsing their support multiset to a set would erase a required distinction and incorrectly report a five-record solution.

The source leaves four cross pairs unspecified: \(ac,ad,bc,bd\). Consequently it admits 16 graph completions. Equation (18) gives two selected marked completions under the minimum-mark policy; it does not reduce the source’s possible graphs to two. The chosen pairings imply different cross adjacencies, none warranted solely by the original overlap.

For the sparse storage tariff (10), a six-record solution has

\[
L=6,\quad I=16,\quad 2A=8,\quad S=36.
\]

A cheaper storage design uses one central record, extends it to one triangle in each leaf, and uses four separate spoke marks for the two remaining outer vertices. It has

\[
L=7,\quad I=16,\quad 2A=4,\quad S=34.
\tag{19}
\]

There are four choices, determined by the selected outer vertex in each leaf. Thus charging correspondence tables changes the selected design.

For exact optimality, let \(p\ge1\) be the number of threads active at all three contexts; at least one is required to cover \(xy\). Let \(d\) be the number of the four outer vertices included in their triangle supports. A remaining outer vertex needs two separate spoke marks. Each full thread costs 16 storage words before its outer-vertex memberships; including an outer vertex adds one word. Hence

\[
S\ge 16p+d+8(4-d)=32+16p-7d,
\quad d\le\min(4,2p).
\tag{20}
\]

For \(p=1\), the bound is 34, attained in (19). For \(p=2\), it is 36. For \(p\ge3\), it is at least 52. Repeated outer memberships cannot improve the bound. This proves the storage optimum, not just its feasibility.

The corresponding local-record count is at least \(3p+2(4-d)\), minimized by \(p=2,d=4\), giving six. If the center must keep its one-record optimum, threshold two gives seven records altogether. Threshold one makes that central cap infeasible at every leaf cost because the spoke singleton traces must also be matched.

## 9. Executable evidence and verification scope

The archive is self-contained and uses Python 3.10 or later with its standard library. It has no dependency on the referenced repository, an optimization package, or network access.

| File | Purpose |
|---|---|
| `coherent.py` | Validate source trees; derive cliques and threads; solve exact weighted covering; output actual record matches; read and navigate the synthesized runtime layout. |
| `verify.py` | Independently check local incidence truth, exposed-trace bijections, record identity, global support restrictions, costs and caps. It does not import the synthesizer. |
| `check_twisted.py` | Independently certify the twisted control’s local optima, failed minimum restrictions, 657,800 excluded seven-mark interfaces, and the 18-record construction. |
| `history.py` | Derive precedence constraints, cycles, exact extension counts, forced/unknown comparisons and retained-history fibers. |
| `make_controls.py` | Generate shuffled source-only graph controls; store their hidden generation key separately. |
| `render.py` | Render the selected incidence rows and correspondence choices without introducing additional mathematical structure. |
| `run_all.py` | Recompute the examples and independent checks, then write the recorded output summary. |
| `tests/` | Behavioral checks, corruption checks, and independent finite enumeration oracles. |

The solver and checker never read `inputs/reviewer_key.json`. It only documents how the opaque control tables were generated.

Run from the extracted archive directory:

```sh
python3 run_all.py
python3 -m unittest discover -s tests -v
```

Individual commands include:

```sh
python3 coherent.py inputs/twisted.json --output outputs/twisted.json
python3 check_twisted.py inputs/twisted.json
python3 coherent.py inputs/duplicate_traces.json --all-optima
python3 coherent.py inputs/duplicate_traces.json --weights '{"local_records":2,"incidences":1,"transport_entries":1}' --all-optima
python3 history.py inputs/histories.json --output outputs/histories-results.json
```

Recorded graph results are:

| Case | Coherent local records | Global identities | Incidence references | Correspondence references |
|---|---:|---:|---:|---:|
| Twisted | 18 | 10 | 60 | 16 |
| Untwisted | 10 | 6 | 40 | 8 |
| Pendant, \(m=3\), minimize summed local records | 6 | 3 | 15 | 6 |
| Pendant, \(m=3\), fix central minimum | 8 = 7 + 1 | 7 | 18 | 2 |
| Pendant, \(m=4\), minimize summed local records | 12 | 6 | 30 | 12 |
| Pendant, \(m=4\), fix central minimum | 14 = 13 + 1 | 13 | 32 | 2 |
| Repeated traces, minimize local records | 6 | 2 | 16 | 8 |
| Repeated traces, minimize (10) | 7 | 5 | 16 | 4 |

The twisted table records the generic solver’s selected optimum, whose eight interface traces consist of four edges and four triangles. The analytical construction and independent lower-bound checker use all eight triangles. Both have nine records per large context. The former has \(I=60\) and \(S=112\); the latter has \(I=64\) and \(S=116\). Every selected witness is independently checked. These two witnesses establish the minimum of \(L\); neither alone proves a minimum for the different objective \(S\).

The independent feasibility checker does not turn an `optimal` label into a proof of optimality. Optimality is established by the complete recurrence, the independent small-instance oracle, and the analytical lower bounds above. Likewise, the theorem for all finite inputs is proved structurally; the finite tests check the implementation and concrete certificates.

The precise executed verification counts and commands are recorded in `VERIFICATION.md` and `outputs/summary.json` in the archive. Malformed source inputs are rejected. Non-tree graph attachments are explicitly outside this synthesizer; they are not returned as mathematical nonexistence results.

## 10. Comparison with the four specified baselines

The comparison uses the pinned code, not inferred capabilities from directory names. The three engines were inspected at `e0905e3`, and the Q120 archive at `1883e67`. Retrieved files were checked against their advertised Git blob identities; the archive’s Git blob SHA is `42aba1cf1722c9f3a50d8740ce7b6b4bcea428f4`. Relevant pinned sources are linked below.

| Baseline | What it already supplies | What this resolution adds |
|---|---|---|
| [Coupled discovery for supplied maps](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e0905e3/tools/engines/compositional_carriers/PROOFS.md) | Jointly derives quotients, local geometries and formulas for supplied cross-sort operations; checks relational lifting and correlations. | Derives auxiliary restrictions and identities from partial source overlaps, selects local families under those restrictions, and treats possible absence of any common source realization separately. |
| [Linked witnesses through a supplied projection](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e0905e3/tools/engines/linked_witness_views/README.md) | Starts with \(W,V\) and a supplied surjection \(p\); derives task refinements, whole-source execution possibilities, and selected/ambiguous/refused lifts. | Constructs the witness alternatives and correspondence from separately supplied subjects before a common \(W\) and its projections have been supplied. |
| [Equivalent presentation comparison](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e0905e3/tools/engines/task_display_discovery/compare_presentations.py) | Verifies a supplied state bijection preserving the named query/update system and compares synthesized memory costs and source conversion costs. | Allows partial overlaps, forgetting, unequal local query domains, and unknown cross judgments; no state isomorphism is assumed. |
| [Q120 archive](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1883e67/docs/research/responses/pending/Q120-reproduction.zip) | Derives auxiliary sorts and incidences from one finite subject; enumerates all local clique supports and fixed-source optima, including the two graph controls’ local families. | Derives source-forced traces, connected mark identities and joint restrictions; proves the exact twisted repair, the central-family frontier, and the repeated-trace/correspondence-cost separation. |

The compositional engine is already joint discovery; describing it as a join of finished pictures would be incorrect. Its `PROOFS.md` already distinguishes an injective joint image from the entire product and gives an exact binary fiber-product criterion under its assumptions. It also explains why different projected membership witnesses need not be one original tuple. The new result does not claim to originate that distinction.

The linked-witness implementation’s supplied source set and projection are material assumptions. Its tests against stitching projected steps from different sources remain appropriate after the present construction has derived a common-witness family. See its [synthesis implementation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e0905e3/tools/engines/linked_witness_views/synth.py) and [semantic-checker tests](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e0905e3/tools/engines/linked_witness_views/test_semantic_checker.py).

Q120 already proves a broad bounded-machine enumeration theorem and already discovers the local \(T(5)\)/\(T(4)\) mark families from opaque tables. Repeating finite synthesis or clique-cover discovery alone would not answer this request. The structural addition is equations (4)–(6), the reconstruction theorem, source/policy failure separation, and the exact new coherence costs. The general connection between local consistency and global realization has established treatments in acyclic database theory and contextuality [2,3]; those theories do not themselves choose the requested auxiliary display policy or tariff.

## 11. Resolution of the requested obligations

| Obligation | Resolution |
|---|---|
| Explicit effective fragment and unbounded finite family | Source trees of arbitrary finite graphs; finite precedence systems; §§2–3 and 7. |
| No supplied pictures, auxiliary IDs, witness correspondence, or global scene | Clique supports, traces, threads and matches are generated from source tables; §§3.2–3.5. |
| Truth domains and unobserved judgments | Observed graph pairs versus unspecified pairs; forced/false/unknown history answers; §§2.1, 3.1 and 7. |
| Forgetting, distinct local kinds and actual versus possible witnesses | Exact fiber criterion, relational images, explicit list/rank-function/precedence-relation types and retained-history fibers; §§2.2 and 7. |
| Route independence or explicit discrepancy | Pullback composition, partial-bijection route proof, invisibility domains and cyclic transposition obstruction; §4. |
| Consistent local answers versus an actual common witness | Source completion checked separately; cycle certificates and exact linear extensions; §§3.1 and 7. |
| Source failure versus representation-policy failure | Conflicting source observations/cyclic histories versus failed mark caps or visibility policy; §§3.5 and 6. |
| Local optimum, alternatives, hidden witnesses, or increased coherent cost | All-optima option; exact control costs and Pareto frontier; hidden-retention charges; §§5–8. |
| Duplicated data, correspondence tables and lookup work charged | Explicit local/runtime/global cost models and executable readers; §5. |
| Structural construction beyond supplied-diagram CSP | Source-derived traces and connected threads, exact reconstruction theorem, greatest-extension normalization and recognized-family formulas; §§3 and 6. |
| Fresh inputs, outputs, local and global evidence | Repeated-trace example; untwisted comparison; additional histories; independent checkers and finite oracles; §§7–9. |
| Comparison with all four specified sources | Pinned source inspection and contract comparison; §10. |

No conjecture is needed for these conclusions. The limits—source theory, visibility threshold, connected identity policy, tariff, and the tree restriction of the graph synthesizer—are part of the stated fragment, not unresolved cases within it.

## References

1. P. Erdős, A. W. Goodman and L. Pósa, *The Representation of a Graph by Set Intersections*, Canadian Journal of Mathematics 18 (1966), 106–112. [Publisher record](https://www.cambridge.org/core/journals/canadian-journal-of-mathematics/article/representation-of-a-graph-by-set-intersections/C1EC0B9CD0270564F05B5A62301BE20D). Used only for the established graph-intersection interpretation; the necessary equivalence is proved in §3.2.
2. C. Beeri, R. Fagin, D. Maier and M. Yannakakis, *On the Desirability of Acyclic Database Schemes*, Journal of the ACM 30(3) (1983), 479–513. [Author-institution record](https://research.ibm.com/publications/on-the-desirability-of-acyclic-database-schemes). Context for acyclic local-to-global consistency; Theorem 1 here is proved independently for the declared mark policy.
3. S. Abramsky and A. Brandenburger, *The Sheaf-Theoretic Structure of Non-Locality and Contextuality*, New Journal of Physics 13 (2011), 113036. [arXiv:1102.0264](https://arxiv.org/abs/1102.0264). Context for separating local agreement from existence of global realizations; no probabilistic or cohomological criterion is assumed in this resolution.
4. The four pinned DiagramaticMaximaliism source references linked in §10. Their precise contracts, rather than their names, determine the comparison.
