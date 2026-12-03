# Q119 resolved: discover task diagrams, then transport the costs actually paid

## Result and scope

There is a constructive solution for effective finite task systems, relative to an explicit graphical instruction set and resource contract. It discovers an interpretation of marks and implementations of the requested observations and edits. It returns either a construction with a separately checkable correctness certificate, or a finite obstruction covering **every design admitted by that contract**. The algorithm works at every finite input size; its completeness does not depend on a fixed catalogue or an arbitrary search cutoff.

Semantic equivalence of presentations preserves the meaning of certified constructions. Preservation of costs requires a costed simulation, or identical access to a common set of implementations after loading. These are additional hypotheses. Loading, decoding, source synchronization, and static routing remain separately charged.

Three structural reductions make this result substantive:

1. For a finite distributive lattice, the minimum number of coordinate chains is the width of its join-irreducible poset. A chain partition and an equally large antichain certify both directions, starting independently from tables or from a poset.
2. For dynamic prefix parity with arbitrary interval-parity summaries, **every admissible design is dominated by a rooted spanning tree**. Discovery therefore optimizes over all such trees, including designs that begin with redundant summaries. A four-bit instance derives a design with two summary inspections per query and two changed summary bits per edit. It also proves infeasibility at smaller budgets.
3. For membership in a regular word language under append edits, residual languages derive a directed transition diagram. Pairwise distinguishing continuations certify the minimum number of persistent states. This is a guarantee for an infinite set of words, not a bounded collection of examples.

The result does not identify a presentation-independent numerical measure of unaided human readability. It identifies exactly which operational quality claims have been proved, and under which reader model. Unrestricted discovery from arbitrary finite rules is impossible; §9 proves the obstruction and separates it from the positive regular-language guarantee.

The accompanying `Q119-replay.zip` provides complete Python programs, independently implemented certificate checkers, original specifications, and replayable positive and negative certificates. The mathematical proofs below establish the general statements; finite execution checks provide additional evidence about the programs.

## 1. Inputs, tasks, and equivalence

### 1.1 Effective finite input

A presentation may give finite sorts, operation tables, and relation tables, or give procedures and complete finite enumerators with explicit finite execution bounds or checked termination evidence. A compiler expands only the part needed for the chosen finite task system. If it expands a succinct description, that expansion is recorded as compilation work. A finite list of models is handled by a tagged disjoint union, with the availability and cost of the model tag specified.

The normalized task data are:

\[
\mathcal T=(X,A,O,\delta,V).
\]

Here:

- \(X\) is the finite set of relevant mathematical states.
- \(A\) is a finite request alphabet. A named index or a tuple of operands is part of a request, so these choices are explicitly quantified.
- \(O\) is the finite set of permitted answers or displayed certificates at the stated output budget.
- \(\delta_a:X\to X\) is the required state after request \(a\). A pure observation has \(\delta_a(x)=x\).
- \(V(x,a,o)\) is a decidable predicate saying that output \(o\) meets the original task at state \(x\).

A deterministic answer is the special case \(V(x,a,o)\iff o=f_a(x)\). A proof task permits several outputs and checks each against the original claim. For example, a path certificate must use original edges, and a lattice certificate must use the original join and meet operations. A false claim can have an allowed counterexample output. If a task instead demands a proof of a false claim, the empty set of acceptable outputs is a genuine infeasibility witness.

Output length, identifiers, and numerical precision are bounded whenever the finite theorem is invoked. An unbounded proof alphabet is not silently replaced by a finite one. Arbitrarily large finite models and arbitrarily large supplied budgets remain permitted.

### 1.2 Which distinctions must be preserved?

The input specifies the distinctions relevant to the task. One may retain every state of \(X\), or first quotient by a certified task congruence.

For deterministic observations, the coarsest such congruence identifies two states exactly when all request histories produce the same observations. It is computable on a finite transition system by partition refinement: initially separate different current outputs, then repeatedly separate states whose request successors belong to different classes. Stabilization takes at most \(|X|-1\) strict refinements. Induction on history length proves that the stabilized relation is precisely observational equivalence.

Thus a task about future language membership may forget a word's exact spelling. A task that later asks to recover the word may not. The supplied reader model must not retain forgotten distinctions through an uncharged identifier.

For certificate-valued specifications, use an explicitly checked congruence preserving the accepted certificate predicates and transitions, or retain all states. Equality of some chosen answers alone is insufficient.

### 1.3 Explicit presentation translations

Let \(P,Q\) be two presentations. For comparison, compile them to the same external request and output interface \(A,O\). Newly named source operations not used by the task do not enlarge that interface. If different interfaces are retained instead, require inverse bijections on their declared relevant request and output quotients; two synonymous source command names need not be two external requests. Accept supplied translations \(F:P\to Q\) and \(G:Q\to P\), together with evidence that:

1. Their round trips equal the identity on the task quotients.
2. Requests and transitions commute with the translations.
3. Answer and certificate translations preserve \(V\), in both directions when equivalence is claimed.

With the interface condition, these conditions induce an isomorphism of normalized task systems. Without it they establish the appropriate semantic simulations, not necessarily an isomorphism of request/output alphabets. A new definable operation, sort, or data format is allowed. A new operation name does not thereby become a unit-cost reader instruction.

In the finite fragment the evidence can be checked exhaustively. For an infinite input, it must belong to a stated decidable verification fragment, or be a proof checked by an explicitly selected proof system. No algorithm for recognizing equivalence of arbitrary theories is assumed.

## 2. Graphical primitives and the cost contract

### 2.1 What the primitives already provide

Fix a task-independent finite instruction palette. One suitable palette provides:

- finite records with visible finite-alphabet fields;
- ordered discrete positions for marks;
- labelled ports and directed links between records;
- inspection of a named field or following one explicitly stored pointer;
- changing one field, moving one mark, or changing one link;
- finite-register Boolean operations and comparisons;
- emission of a bounded answer or proof inscription.

Labels, addresses, tick positions, and coordinates have finite precision. Every stored endpoint or pointer consumes bits. A mark's position cannot encode an arbitrary real number at unit cost. Reading a whole scene, finding every crossing, following an unbounded path, testing connectivity, or evaluating a source-defined operation is **not** one primitive inspection.

The primitives supply addressability, the distinction between symbols, local incidence, and the chosen discrete ordering of positions. They do not supply the lattice axes, parity summaries, residual states, or compound visible steps constructed below. These are outputs of discovery.

A renderer can draw records on a grid, positions on strips, and stored pointers as arrows. The renderer's job is to display the derived discrete data. It does not add semantic observations unavailable to the declared reader.

### 2.2 Resources

The full contract records at least:

| Resource | What is charged |
|---|---|
| Discovery run | Time and workspace spent finding an implementation; reported separately from the implementation optimum |
| Preprocessing/compilation | Expanding source data and constructing a selected implementation's static metadata and summaries |
| Loading | Reading the current source value and writing its initial marks and auxiliary state |
| Immutable storage | Design-specific code, tables, labels, topology, routing, and decoding dictionaries |
| Mutable persistent storage | All marks, caches, auxiliary fields, and control information that survive requests |
| Working storage | Registers, counters, pointer values, and temporary state during a request |
| Inspections | Each field or word read, including routing and decoder reads when used |
| Changes | Each field or word written, including cache repair and source synchronization |
| Computation | Each operation in the chosen bit, word, or reader instruction model |
| Output | Writing the accepted answer format or proof certificate |
| Source access | Every permitted source operation, at its declared cost or compiled expansion cost |

The reference finite-cell program uses a narrower, explicit cell-probe contract: immutable branching code and local control computation are unrestricted; the budgets count mutable binary cells, reads, and writes. It does not claim an optimum for total code size or elapsed time. The full theorem can instead charge code and arithmetic. Its implementation optimum does not optimize the time taken by the synthesizer to find that optimum. If preprocessing is included in an optimization claim, its actual bounded program is part of each candidate and is verified under the source-access contract. A total development-time report adds discovery time separately.

In a word model, state the word width. A unit comparison of integers in \([0,m]\) presupposes a word of at least \(\lceil\log_2(m+1)\rceil\) bits. The corresponding bit model may have a different bound.

### 2.3 Interpretation and history

A design has an interpretation relation

\[
I\subseteq X\times C,
\]

where \(C\) is its finite set of persistent configurations. It also has a loader \(\ell\), and one reader/editor routine \(R_a\) per request. Require:

\[
(x,\ell(x))\in I,
\]

and, for every \((x,c)\in I\),

\[
R_a(c)=(c',o)
\quad\Longrightarrow\quad
V(x,a,o)\ \land\ (\delta_a(x),c')\in I.
\tag{1}
\]

The routine must terminate within its stated resource budget. A read-only task can require \(c'=c\). A different contract may permit observations to update a cache.

Several persistent configurations may denote the same mathematical state. This is necessary for history-dependent editors. An invariant restricted to one encoding per state would miss admissible competitors. When full faithfulness is required, no persistent configuration denotes two distinct relevant states. Equivalently, the interpretation is a partial decoder \(C\rightharpoonup X\), with possibly several preimages for each state.

The interpretation relation is mathematical certificate data. It is not an executable decoder offered to the reader for free. If an operation actually decodes a state, its instructions and accesses are charged. If a task requires reconstruction of an original source value, add that reconstruction as a request with its own output and resource requirements.

**Soundness.** Equation (1), applied inductively, proves every accepted output and every resulting mathematical state along every finite request history. It also proves any worst-case per-request bounds checked on every pair in \(I\). This includes persistent caches and arbitrary edit histories.

## 3. A complete finite discovery theorem

### Theorem 1: bounded discovery with independently checkable rejection

Given an effective finite task system, the primitive palette above, and a finite resource contract bounding all stored data and request execution, there is a terminating algorithm that:

1. constructs the static and mutable marks, their interpretation, a loader, and the request routines satisfying the contract; or
2. returns a finite, independently checkable obstruction to every admissible design at that contract.

No target data structure, interpretation map, graphical proof step, or finished diagram is an input.

There are two precise versions of the finiteness hypothesis:

**Fully charged version.** Bound the bits in immutable advice/code, mutable persistent state, and transient registers; bound each routine's execution steps, and bound loading if loading is part of the decision problem. Enumerate all native programs and data satisfying those bounds. The instruction alphabet and address range are finite. Loops are allowed, but a run exceeding its step budget fails.

**Cell-probe version.** Permit unrestricted immutable code and local computation, but bound finite-alphabet mutable storage and the number of probes/local changes in each request. External request parameters and outputs range over finite sets. Every routine then has an equivalent finite decision tree whose branches are probe outcomes. If the maximum outcome count is \(r\) and the interaction bound is \(t\), its depth is at most \(t\), with at most

\[
1+r+\cdots+r^t
\]

nodes. This is a completeness bound derived from the interaction contract. It is not an arbitrary limit on source program length.

Tree expansion need not preserve code size. Consequently the first version enumerates bounded native code when code storage matters; it does not use tree expansion to justify a code-size optimum.

### 3.1 Construction

The finite search proceeds as follows.

1. Validate the original input and its finite task compilation. Enumerate all persistent graphical configurations permitted by the memory, precision, and topology bounds. Static topology is included among candidate designs, and mutable topology among configurations.
2. Enumerate candidate loaders and interpretation relations, or enumerate controllers and compute their reachable interpretation relation. Require a legal initial configuration for each allowed input.
3. Synthesize request routines using the primitive instruction semantics. Each test branches only on observations the reader can actually make. Each change uses a permitted local action. For a proof task, a successful output leaf supplies an actual certificate accepted by \(V\).
4. Check equation (1), termination, and the resource counters against the original task tables. Return the first satisfying design, or optimize over the finite feasible set under the stated ordering.

No original source-state index is available after loading unless the contract explicitly retains and charges it. No preprocessing tailored to the *current hidden state* may be moved into immutable code for free. Static code can depend on the fixed subject and task; loading supplies the variable state.

### 3.2 Why the search covers every admitted design

In the fully charged version every admitted program and every stored bit string belongs to the enumerated finite sets. In the cell-probe version, unfold an admitted routine by its possible observation transcripts. All local computation between interactions can be replaced by the action it selects for that finite transcript. This gives one of the enumerated trees without increasing probes or changes.

For either version, take any admitted correct implementation and form

\[
I_D=\{(x,c): (x,c)\text{ is reachable after loading and some request history}\}.
\]

All persistent state is included in \(c\). Therefore \(I_D\subseteq X\times C\) is finite, is included in the search, and satisfies (1). History dependence does not evade the enumeration. This proves completeness.

### 3.3 Positive checker

The checker reads the original specification independently. It checks the interpretation and initial states, simulates each routine for every admissible interpretation pair and request, validates the original output predicate, checks the resulting interpretation pair, and counts the actual primitive operations. It need not trust the synthesizer's task labels, claimed cost, or verdict.

For a source-specific structural certificate, exhaustive simulation can be replaced by a proved symbolic checker. The lattice antichain, parity XOR identities, and language-product checks below are examples.

### 3.4 Negative checker

A finite rejection can be certified in either of two ways.

**Native-program exhaustion.** Fix the contract's finite candidate enumeration. For every candidate provide a failing initialization or an original input/request history followed by its failing bounded execution trace. The checker verifies both complete candidate coverage and each failure. A shortest history to a failing reachable pair has length less than \(|X||C|\), since a repeated pair can be removed. Invalid code is rejected by a finite syntax or budget witness.

**Instruction-choice refutation.** The supplied finite-cell implementation uses a more compact proof. For a fixed interpretation, a search node records a set of pairs \((x,c)\), remaining read/write budgets, and the requested operation. A leaf is legal exactly when all its pairs permit the same answer, or all edited configurations denote the required successor states. A losing node proves:

- no legal terminal action is available;
- for every possible read instruction, at least one resulting observation branch is losing;
- for every possible write instruction, the resulting node is losing.

Every edge decreases the remaining interaction budget. The checker verifies this well-founded proof graph and its exhaustive instruction coverage. A complete negative certificate gives a losing root for at least one request under **each** admissible interpretation. Missing interpretations or missing next instructions invalidate the certificate.

An interrupted run, an allocation failure, a time limit, and an unevaluated candidate have no negative mathematical meaning. The programs report infeasibility only with the stated complete certificate.

### 3.5 Nontrivial positive coverage and global optimization

Every finite deterministic task with \(N\ge1\) relevant states has a faithful tabular implementation: encode the current state in \(b=\lceil\log_2N\rceil\) bits, read those bits, and use the fixed task table to return the answer or write the next \(b\)-bit state. Its static tables/code, loading, output, and decoding are charged according to the selected contract. A proof task has the same construction if each required input admits an effectively obtainable bounded certificate.

This fallback supplies a computable finite resource upper bound. It is not presented as a good diagram. The search can derive a better interpretation, topology, or editor before reaching it.

For a scalar objective that gives every unbounded implementation resource a strictly positive computable rational weight, this fallback also gives a finite sublevel set covering every possible better competitor. Apply Theorem 1 on that sublevel set to obtain a global implementation optimum over the declared class. The search's own running time is outside that objective. Resources with zero objective weight must instead have explicit bounds or a proved elimination theorem. One cannot claim an unrestricted optimum merely because a particular catalogue was exhausted.

The interval-parity reduction in §7 supplies such an elimination theorem: it removes any need for an arbitrary bound on redundant interval summaries.

## 4. What transports, and in which direction

### Theorem 2: semantic transport

Let \(F,G\) induce inverse maps on the relevant task quotients and preserve the task predicates and edits. A certified design for \(Q\) gives a semantically correct design for \(P\) by translating its initialization, request parameters, and returned outputs. The transported interpretation is

\[
I_P(x,c)\iff I_Q(Fx,c).
\]

Substitution into (1) proves soundness. No cost conclusion follows from this equation alone.

### 4.1 Costed simulation

Suppose an implementation \(D_Q\) can actually be run from \(P\). For a source state \(x\) and a request history \(\tau=(a_1,\ldots,a_k)\), an explicit upper bound is

\[
\begin{aligned}
C_P^{D_Q}(x,\tau)\le{}&
\operatorname{compile}_{P\to Q}
+\operatorname{load}_{P\to Q}(x)
+L_Q(Fx)\\
&+\sum_{j=1}^{k}\bigl(
\operatorname{request}_{P\to Q}(a_j)
+c_Q(D_Q,Fa_j)
+\operatorname{answer}_{Q\to P}(o_j)
+\operatorname{sync}_j\bigr).
\end{aligned}
\tag{2}
\]

This can be a componentwise vector inequality for additive resources such as reads, writes, arithmetic, and output. Here compilation means constructing the known selected implementation and its adapter; discovery/search time, if wanted in a total report, is added separately. The synchronization term is zero only when no additional source-format state must be kept current. Storage has a separate bound on maximum simultaneous live data, rather than a sum of a temporary array over all requests. Loading or coordinate conversion paid once is not charged again; a decoder invoked on every answer is charged every time.

The reverse transport has its own costs. Do not substitute the \(P\to Q\) bound for the \(Q\to P\) bound.

For a fixed scalar resource objective, if **every** \(Q\)-design has a \(P\)-implementation of cost at most \(\alpha_{P\leftarrow Q}c+\beta_{P\leftarrow Q}\), then

\[
\mathrm{OPT}_P\le
\alpha_{P\leftarrow Q}\mathrm{OPT}_Q+\beta_{P\leftarrow Q}.
\tag{3}
\]

If the converse simulation also holds, with its own constants, then

\[
\frac{\mathrm{OPT}_Q-\beta_{Q\leftarrow P}}
     {\alpha_{Q\leftarrow P}}
\le\mathrm{OPT}_P
\le\alpha_{P\leftarrow Q}\mathrm{OPT}_Q+\beta_{P\leftarrow Q},
\tag{4}
\]

for positive \(\alpha\), with nonnegativity supplying a stronger lower bound if necessary. More general componentwise transformations of resource vectors give corresponding inclusions of attainable cost regions. Amortized bounds require a trace simulation including potential changes or synchronization across the whole trace; a per-answer commuting square does not establish them.

### 4.2 Exact agreement after loading

Suppose both inputs can load into the same admissible designs; every such design is available from either input; post-loading source access is the same; and identical operations have identical costs. Pulling the interpretation back along the task isomorphism then gives a cost-preserving bijection of admissible post-loading implementations. Therefore their attainable cost regions, Pareto frontiers, and optima agree exactly.

This statement concerns the **set of attainable bounds**, not necessarily the particular witness returned by a search that chooses between ties. It does not identify compilation costs, loading costs, output reconstructions, or maintenance of an additional original-format copy. Equation (2) retains those differences.

The discovery algorithm can run from each presentation independently. One method is to construct its finite task system and choose the lexicographically least encoding among all finite relabellings; isomorphic task systems then have the same canonical table. Run the same synthesis problem on that table and transport its interpretation back to the supplied source. This can be very expensive and does not make normalization free. A structural compiler can avoid that expansion, as the poset construction does in §6.

## 5. Why identical drawings are the wrong invariance requirement

Consider a subject with two distinct elements and no structure distinguishing them. Its automorphism interchanges the elements. A rule selecting which element occupies a distinguished leftmost position cannot commute with that automorphism: the selected element would have to be fixed, but neither is.

This is a precise obstruction to assigning distinct positions in a fixed ordered medium when those positions are held fixed under source automorphisms. It is not an obstruction to equivariant abstract graph constructions, sound discovery, or cost invariance.

The attainable result is an isomorphism class of designs, the set of optimal designs, or an orbit under the explicitly allowed graphical symmetries. Alternatively, use an external ordering to break ties and acknowledge that the representative depends on it. Cost comparisons quotient by symmetries only when those symmetries preserve the reader's permitted actions and costs. A rotation preserving a drawing's mathematical meaning need not preserve a directional access policy.

## 6. Distributive lattice control

Let \(L\) be a finite nonempty distributive lattice, \(N=|L|\), \(P=J(L)\) its nonzero join-irreducibles, \(m=|P|\), and \(w=\operatorname{width}(P)\). A coordinatewise lattice design is an injective map

\[
e:L\longrightarrow\prod_{i=1}^{d}C_i
\]

into chains, with join and meet implemented by coordinatewise maximum and minimum. The factors may have different lengths. We use the empty-product convention, so the singleton lattice has dimension zero.

### Theorem 3: minimum dimension and constructive discovery

\[
\boxed{d_{\min}=\operatorname{width}(J(L)).}
\tag{5}

This is the classical distributive-lattice chain embedding result; Dilworth's decomposition and embedding theorems and Trotter's formulation are the relevant sources [R1, R2]. The following proof specifies the construction and the lower-bound quantifiers needed here.

### 6.1 Recover the same semantic poset independently

From tables define \(x\le y\iff x\wedge y=x\). Compute the bottom element. For each nonzero \(j\), form

\[
j_* = \bigvee\{x:x<j\}.
\]

Then \(j\) is join-irreducible exactly when \(j_*<j\). To prove this test, if \(j\) is a join of two strict predecessors then the displayed join equals \(j\). Conversely, a finite join of strict predecessors equal to \(j\) contradicts join-irreducibility, by repeated application of its binary definition. The accepted \(j_*\) is also the unique lower cover of \(j\).

The maps

\[
\Phi(x)=\{j\in J(L):j\le x\},\qquad
\Psi(I)=\bigvee_{j\in I}j
\tag{6}
\]

are inverse lattice isomorphisms between \(L\) and the ideals of \(P\).

For completeness, every element is a join of its join-irreducible predecessors, by induction down the finite order. In a distributive lattice a join-irreducible \(j\) is join-prime: from \(j\le x\vee y\), distributivity gives

\[
j=(j\wedge x)\vee(j\wedge y),
\]

so one term equals \(j\). Thus \(\Phi\) sends joins to unions and meets to intersections. The predecessor decomposition proves \(\Psi\Phi=1\). If \(j\le\bigvee I\), finite join-primeness gives \(j\le k\) for some \(k\in I\), and downward closure gives \(j\in I\); hence \(\Phi\Psi=1\).

Starting instead from a finite poset \(P\), the join-irreducibles of its ideal lattice are exactly the principal ideals \(\downarrow p\). Indeed a principal ideal cannot be a union of two proper ideals, while every ideal is a finite union of principal ideals. Therefore the two starting presentations recover isomorphic posets. The poset route does not need to enumerate all ideals.

### 6.2 Derive axes and valid mark positions

Partition \(P\) into increasing chains

\[
C_i=(p_{i,1}<\cdots<p_{i,n_i}).
\]

For an ideal \(I\), put one cut mark on each derived strip, at

\[
c_i(I)=|I\cap C_i|\in\{0,\ldots,n_i\}.
\tag{7}
\]

The intersection is a prefix. Consequently

\[
I\subseteq J\iff c(I)\le c(J),\qquad
c(I\cup J)=\max(c(I),c(J)),\qquad
c(I\cap J)=\min(c(I),c(J)).
\tag{8}
\]

The visible join step compares the two cuts on each strip and places the output cut at the larger position; meet uses the smaller position. These compound steps are derived from (7)–(8). The primitive palette supplies ordered positions, comparison, and marker placement.

Not every tuple in the ambient product is valid. Define

\[
h_{ij}(0)=0,\qquad
h_{ij}(t)=\max(\{r:p_{i,r}\le p_{j,t}\}\cup\{0\}).
\]

Then the exact validity conditions are

\[
0\le x_i\le n_i,
\qquad h_{ij}(x_j)\le x_i\quad\text{for all }i,j.
\tag{9}
\]

Necessity is downward closure. For sufficiency, if selected \(p_{j,s}\) has predecessor \(p_{i,r}\), then \(s\le x_j\) and \(r\le h_{ij}(x_j)\le x_i\), so the predecessor is selected. These constraints also specify the marks' interpretation without requiring a drawing from the other presentation.

### 6.3 Construct and certify a minimum chain partition

Build a bipartite graph with two copies of every \(p\in P\), and edge \(p_Lq_R\) for **every** strict comparison \(p<q\). Compute a maximum matching by augmenting paths. Its directed matching edges form disjoint increasing paths, so a matching of size \(\nu\) gives \(m-\nu\) chains.

The alternating-search construction also yields a vertex cover of size \(\nu\): start from unmatched left vertices, follow unmatched edges left to right and matching edges right to left, and use unreached left vertices together with reached right vertices. There is no augmenting path; the resulting set covers every edge and uses exactly one endpoint of every matched pair. Labels whose two copies both avoid this cover form an antichain of size at least \(m-\nu\). The chain partition bounds every antichain by \(m-\nu\), giving equality.

An independent checker needs only the resulting chains and antichain. It checks that the chains partition the original poset, successive chain elements are strictly ordered, and the equally large antichain has no comparable pair. It need not trust or rerun matching.

Using only Hasse edges is incorrect. In \(a,b<x<c,d\), the correct chains can be \((a,x,c)\) and \((b,d)\). The necessary matching edge \(b<d\) is a transitive comparison, not a cover.

### 6.4 Lower bound over every competing embedding

Let \(e:L\to\prod_{i=1}^d C_i\) be any injective meet-preserving map. It need not preserve target endpoints or lattice covers. For each coordinate set

\[
S_i=\{j\in J(L):e_i(j)>e_i(j_*)\}.
\]

Monotonicity and injectivity show that the \(S_i\) cover \(J(L)\). Each \(S_i\) is a chain. If incomparable \(j,k\) both belonged to \(S_i\), choose their order in the target chain so that \(e_i(j)\le e_i(k)\). Meet preservation gives

\[
e_i(j\wedge k)=e_i(j),
\]

while \(j\wedge k<j\) gives

\[
e_i(j\wedge k)\le e_i(j_*)<e_i(j),
\]

a contradiction. An antichain of size \(w\) therefore requires at least \(w\) coordinates. The chain construction attains this bound. An antichain of size \(d+1\) is a checkable obstruction to **all** coordinatewise lattice embeddings with at most \(d\) factors.

This proof also exposes finite-alphabet capacity. If coordinate \(i\) has at most \(q_i\) values, its active chain \(S_i\) has at most \(q_i-1\) elements. Assigning each join-irreducible to an active coordinate gives a chain partition subject to those capacities; conversely such a partition constructs an embedding. An arbitrarily large coordinate alphabet cannot be silently supplied as one bit.

### 6.5 Concrete control

Take \(P=\{a,b,c,d\}\) with \(a<b\), \(c<d\), and \(a<d\). Chains \((a,b),(c,d)\) and antichain \(\{a,c\}\) certify width two. The valid coordinates are

\[
\{0,1,2\}^2\setminus\{(0,2)\},
\]

because selecting \(d\) requires selecting \(a\). There are eight ideals.

| Task datum | Ideal | Coordinates |
|---|---|---|
| First operand | \(\{a,b\}\) | \((2,0)\) |
| Second operand | \(\{a,c,d\}\) | \((1,2)\) |
| Join | \(P\) | \((2,2)\) |
| Meet | \(\{a\}\) | \((1,0)\) |

The operands are incomparable. The source tables and the source poset independently recover minimum dimension two. Their choice between equally good chain partitions need not be literally identical.

### 6.6 Loading, source access, and changed tasks

Under unit-cost table accesses, full table validation is \(O(N^3)\): check the lattice and distributive identities. A failing identity gives an original-label tuple witnessing invalid input; this is distinct from a dimension-budget rejection on a valid input. Extracting join-irreducibles by the scan in §6.1 takes \(O(N^2)\). Elementary matching takes \(O(m^3)\). Thus the whole table route has an \(O(N^3)\) upper bound, or \(O(N^2+m^3)\) when distributivity is trusted.

For an explicit \(m\)-vertex poset given by order-generating edges, compute transitive closure and the chain partition in polynomial time, for example \(O(m^3)\). Here the poset is succinct **relative to its ideal lattice**; this does not promise polynomial time when the poset itself has exponentially many circuit-specified vertices.

An \(m\)-element antichain has \(2^m\) ideals. Materializing all ideal membership vectors takes \(m2^m\) bits. Materializing both operation tables takes \(\Theta(N^2\log N)\) bits, reaching \(\Theta(m4^m)\). The generic finite normalization may pay this expansion; the structural poset construction avoids it.

With valid coordinate tuples already loaded, comparison, join, and meet take \(O(w)\) scalar work, and writing a complete tuple takes \(w\) scalar writes. Static chain names, source comparisons, and the compatibility data are additional storage. Per ideal, the cut fields need

\[
\sum_i\lceil\log_2(n_i+1)\rceil
\]

bits when separately packed.

Without a precomputed dictionary, load a source lattice label by binary searching the monotone predicate \(p_{i,r}\le x\) on each chain. This uses at most \(\sum_i\lceil\log_2(n_i+1)\rceil\) source comparisons and \(w\) output writes. The same method applies to randomly addressable, promised-valid ideal membership bits. An optional full label-to-coordinate dictionary costs \(O(Nw)\) scalar storage and \(O(Nm)\) source comparisons to build.

To return an original table label from cuts, compute

\[
x=\bigvee_{i:x_i>0}p_{i,x_i}.
\]

This uses at most \(w\) original joins plus index accesses. If source operations are forbidden after loading, use and charge a separately preprocessed decoder instead. Returning an explicit ideal list requires \(O(w+|I|)\) output work; returning its membership bitvector requires \(m\) bit writes. Returning the cut tuple avoids those costs only when the task accepts that answer format.

If unit-cost access to the original join and meet tables remains available, a source-label join or meet already takes one lookup. Equation (5) then remains a dimension optimum; it is not a speedup theorem.

Changing the task gives the following precise consequences:

- **Named membership.** Given the stored map \(p\mapsto(i,r)\), membership is \(r\le x_i\): one cut read plus name-map access and comparison.
- **Adjoin an element and its required predecessors.** For \(I'=I\cup\downarrow p\), use \(x_i'=\max(x_i,c_i(\downarrow p))\). Precompute and charge these vectors.
- **Delete an element and its required successors.** For \(I'=I\setminus\uparrow p\), let \(t_i(p)=\min(\{r:p\le p_{i,r}\}\cup\{n_i+1\})\); then \(x_i'=\min(x_i,t_i(p)-1)\). Both closure-respecting edits take \(O(w)\) coordinate work with the metadata loaded.
- **Arbitrary movement of one cut.** This need not preserve (9). Its validation or repair is an additional operation.
- **Equality alone.** One scalar identifier suffices when \(N>1\), but its scalar order has no promised relation to lattice order.
- **Coordinatewise order alone.** Dropping join/meet while retaining an injective order embedding does not reduce the minimum for this lattice. For an antichain \(A=\{a_1,\ldots,a_w\}\), put \(D=\downarrow A\setminus A\). The ideals \(D\cup B\), \(B\subseteq A\), form a Boolean interval. Each non-order pair \(D\cup\{a_i\}\not\subseteq D\cup(A\setminus\{a_i\})\) requires a reversing coordinate; two different pairs cannot use the same coordinate because the cross pairs are ordered. Hence at least \(w\) coordinates are still necessary.

This last statement is about the order dimension of the **ideal lattice**, not an assertion that every poset's order dimension equals its width.

## 7. Prefix parity: derive and optimize an auxiliary hierarchy

Let \(x=(x_1,\ldots,x_n)\in\mathbb F_2^n\), with

\[
p_0=0,\qquad p_i=x_1\oplus\cdots\oplus x_i.
\]

The requests are: read \(p_i\), and replace \(x_j\) by \(x_j\oplus1\). The raw-bit and cumulative-parity presentations are inverse because

\[
x_i=p_{i-1}\oplus p_i.
\tag{10}
\]

### 7.1 What the two original encodings prove

With only the raw bits available, an exact deterministic reading of \(p_n\) has worst-case cost \(n\) bit inspections. On the all-zero execution path, any uninspected bit could be flipped without changing the observed transcript, while changing the answer. Reading all bits attains the bound.

With explicit cells for \(p_1,\ldots,p_n\), a named query uses one summary inspection. Flipping \(x_j\) changes precisely \(p_j,\ldots,p_n\), so the invariant requires \(n-j+1\) cell changes. In a read/write implementation, each toggle is one bit read, one XOR, and one bit write.

These are bounds for the specified encodings. They do not prove a lower bound over all graphical designs.

### 7.2 The admissible interval-summary class

Now allow **any finite collection of nonempty contiguous interval parities**, each stored in an explicit mutable bit cell:

\[
z_{ab}=x_{a+1}\oplus\cdots\oplus x_b=p_a\oplus p_b,
\qquad 0\le a<b\le n.
\tag{11}
\]

The collection may have redundant summaries. Every cell must satisfy (11) after loading and after every completed edit. There is no other data-dependent persistent state, no source oracle after loading, and no state-dependent implicit address permutation. Static routing and the current operation's registers are accounted for below. Query routines may be arbitrary exact deterministic adaptive readers; they are not assumed in advance to follow a tree or XOR a fixed list.

The universally compared coordinates are worst-case summary-bit inspections \(q\), changed summary bits \(u\), and mutable summary storage. This class is broader than raw bits, prefix bits, a fixed dyadic hierarchy, or a supplied finite gallery.

For exact static-route accounting, additionally specify the **explicit unshared route-list implementation subclass**: each query follows its stored edge-identifier path, and each edit follows its stored complete list of crossing edges. Different requests have separate route lists. The executable source field `routing: explicit-unshared-routes` selects this convention. Claims about route-list budgets and the full routing-sensitive objective apply to this subclass. A reader that computes its addresses arithmetically may need less static storage; it remains covered by the general dynamic \(q,u\) lower bounds, but is not a competitor for the route-list storage optimum.

### Theorem 4: complete reduction to rooted spanning trees

For every design in the arbitrary-reader interval-summary class, there is a design whose summaries form a tree on vertices \(\{0,\ldots,n\}\), with no larger \(q\), \(u\), or mutable summary storage. Within the explicit unshared route-list subclass, the replacement also has no larger route-list storage. For a tree \(T\), the exact dynamic costs are

\[
q(T)=\max_i d_T(0,i),
\qquad
u(T)=\max_{1\le j\le n}|\delta_T(\{0,\ldots,j-1\})|.
\tag{12}
\]

Thus exact synthesis and optimization over **all interval-summary designs** reduce to a finite optimization over all labelled spanning trees. The bound of \(n\) summaries is proved, not supplied as a search cutoff.

**Proof.** Regard an interval cell \(z_{ab}\) as an edge \(\{a,b\}\). Let the resulting graph be \(H\). An exact reader for \(p_i\), run on the all-zero input, must inspect edges connecting vertex \(0\) to vertex \(i\). Otherwise assign prefix value one to the connected vertex set of \(i\) in the inspected subgraph and zero to all other connected vertex sets. Equation (10) defines a valid raw word. Every inspected edge still has value zero, but \(p_i=1\), contradicting exactness. Therefore every exact reader has a worst-case path of at least \(d_H(0,i)\) inspections. XOR along a shortest path attains that number.

Every vertex must consequently be connected to \(0\), so \(H\) has at least \(n\) edges. A flip of \(x_j\) toggles all \(p_k\) with \(k\ge j\). Equation (11) changes exactly on edges crossing the cut \(\{0,\ldots,j-1\}\). Each such explicit cell must be changed. Toggling precisely those cells attains the bound.

Take a breadth-first spanning tree rooted at \(0\). It preserves every distance \(d_H(0,i)\), removes edges from every cut, and uses exactly \(n\) summaries. In the explicit-list subclass, shortest query lists do not grow and complete edit lists can only shrink. Repeated copies of an interval summary can also be removed. This proves the claimed dominance coordinates. It does not establish static-storage dominance over address-computing readers, or dominance for a different geometry or parallel-time objective. ∎

The tree is an auxiliary structure derived from the requested linear forms \(p_i\): their pairwise differences are the possible stored interval summaries. Connectivity expresses exact recoverability; the request and edit costs determine which topology is selected.

### 7.3 Exact discovery, rejection, and all-size coverage

Enumerate Prüfer sequences of length \(n-1\) over \(\{0,\ldots,n\}\). The standard deletion/reconstruction bijection enumerates every labelled tree exactly once: repeatedly remove the least labelled leaf and record its neighbour; reconstruction repeatedly joins the least label absent from the remaining sequence to its first entry, then joins the final two labels. Thus there are exactly

\[
(n+1)^{n-1}
\]

candidates, for \(n\ge1\). The algorithm has no fixed upper bound on \(n\). The cost per tree is polynomial; the total search is deliberately exponential.

For each candidate compute every root distance and every ordered cut size. Check the storage and operation budgets. The positive certificate gives the edge intervals, query paths, edit lists, exact cost vector, and source binding. The negative certificate gives a checked cost record for every Prüfer sequence; the verifier reconstructs all trees independently and rejects missing, false, or extra records. Theorem 4 makes this an obstruction to every interval-summary design, including larger redundant graphs, when only dynamic-space and \(q,u\) budgets are imposed. If a route-storage budget is also imposed, completeness is for the explicitly declared unshared-list subclass.

This is stronger than reporting that a search up to \(n\) cells found nothing: the dominance proof establishes that a larger interval-summary design could not help.

An all-\(n\) qualifying design also follows constructively. For \(j=1,\ldots,n\), use edge

\[
\{j-\operatorname{lowbit}(j),j\}.
\tag{13}
\]

The parent is smaller, and repeatedly clearing the lowest set bit reaches zero, so these edges form a tree. A root path has \(\operatorname{popcount}(j)\) edges. For any raw position \(k\), at most one interval of each dyadic length crosses its cut. Therefore, with \(h=1+\lfloor\log_2n\rfloor\),

\[
q\le h,\qquad u\le h.
\]

This familiar binary indexed construction is a guaranteed candidate, not an assumption fed to discovery [R3]. The exact search can choose a different tree.

### 7.4 A discovered four-bit design and its complete frontier

For \(n=4\), the search evaluates all \(5^3=125\) trees. It derives

\[
E(T)=\{\{0,1\},\{0,2\},\{2,3\},\{2,4\}\},
\]

or, equivalently, these stored summaries:

| Cell | Stored bit | Prefix-index edge |
|---|---|---|
| \(z_1\) | \(x_1\) | \(0\! -\!1\) |
| \(z_2\) | \(x_1\oplus x_2\) | \(0\! -\!2\) |
| \(z_3\) | \(x_3\) | \(2\! -\!3\) |
| \(z_4\) | \(x_3\oplus x_4\) | \(2\! -\!4\) |

The procedures are fully specified:

\[
\begin{array}{llll}
p_1=z_1,&p_2=z_2,&p_3=z_2\oplus z_3,&p_4=z_2\oplus z_4;\\
\operatorname{flip}_1:\{z_1,z_2\},&
\operatorname{flip}_2:\{z_2\},&
\operatorname{flip}_3:\{z_3,z_4\},&
\operatorname{flip}_4:\{z_4\}.
\end{array}
\]

Hence \(q=u=2\). The complete dynamic-probe/edit frontier for four bits is

\[
\boxed{(q,u)\in\{(1,4),(2,2),(4,1)\}.}
\tag{14}

The path of adjacent prefix indices realizes raw bits and gives \((4,1)\); the star at zero realizes prefix bits and gives \((1,4)\). The selected branching tree realizes the middle point. The declared search objective in the explicit-list subclass is lexicographic: first minimize \(\max(q,u)\), then \(q+u\), then \(q\), \(u\), total route entries, and the edge-list tie breaker. The dynamic frontier (14) also applies to arbitrary adaptive readers in the larger interval-summary class, since there is no additional route budget in this control. A query budget of one selects the prefix star; an edit budget of one selects the raw path. These conclusions follow from the whole-class search and certificate, not the three examples alone.

For three bits, all 16 trees give frontier \((1,3),(2,2),(3,1)\). An eight-bit witness with \((q,u)=(3,2)\) is also independently checked in the bundle, but its search stops at the first qualifying witness and makes **no optimality claim**.

### 7.5 An infeasible control beyond the interval class

For \(n\ge2\), suppose arbitrary binary cells and arbitrary nonlinear encodings are allowed, but every named prefix query may inspect at most one cell, query addressing has no state-dependent free input, and a bit flip may change at most one persistent bit. Exact maintenance is impossible.

The first prefix query must inspect a fixed cell whose bit determines \(p_1\). Since \(p_1\) takes both values, that bit equals \(p_1\) or its complement. The second query similarly needs a bit equal to \(p_2\) or its complement. The two cells must be distinct because \(p_1,p_2\) range independently over all four pairs. Flipping \(x_1\) changes both required cell values, demanding at least two changes. Extra persistent selector bits or reader memory do not evade this result if counted and if queries still have only one observation; an uncharged state-dependent address would violate its hypothesis.

The finite-cell kernel additionally produces a concrete exhaustive refutation for \(n=2\), two mutable bits, one query read, at most two edit reads, and one edit write. It checks all 24 faithful interpretations and 344 losing proof nodes. This quantifies over nonlinear encodings and arbitrary bounded adaptive read/write routines in that contract. It is separate from the interval-tree optimization theorem.

### 7.6 Routing, loading, and sustaining the original presentation

Equation (14) counts **dynamic summary probes and changes**, not all computer instructions. The replay uses explicit route lists. If

\[
R=\sum_i d_T(0,i)+\sum_j|\delta_T(\{0,\ldots,j-1\})|,
\]

store \(R\) edge identifiers, four directory words per input position, and two endpoint words per edge. This is \(6n+R\) static words, in addition to the \(n\) mutable summary bits and the fixed interpreter. The implementation uses separately named arrays and fields: dynamic bits, query directories, edit directories, endpoint fields, and route entries. Bank selection is fixed by the interpreter; a stored address is an offset in the selected bank. The word width is

\[
\omega=\left\lceil\log_2(\max(n,R)+1)\right\rceil.
\]

The reader uses two working parity bits and five working address words. A single unified memory-address space would instead need sufficient address width for the combined allocation.

A query of path length \(q_i\) uses \(q_i\) summary inspections, \(q_i+2\) static routing inspections, and \(q_i-1\) XORs, then emits one answer bit. An edit changing \(u_j\) summaries uses \(u_j\) summary inspections, \(u_j+2\) routing inspections, \(u_j\) XORs, and \(u_j\) summary writes. An acknowledgement, if required, is additional output. The named index is already supplied as the request parameter; parsing or reading its external encoding is additional interface work. Loop arithmetic and instruction execution take additional linear word time. These counts do not pretend that route access is free. For the four-bit witness, \(R=12\), \(\omega=4\), and the static data use 36 separately banked words, or 144 bits.

Let \(d_0\) be the number of tree edges incident with prefix index zero. A raw-source loader reads the \(n\) bits, computes and stores a temporary \(n\)-bit prefix array, then writes the edge summaries. Its explicit parity-data counts are \(n\) source reads, \(n\) temporary writes, \(2n-d_0\) temporary reads, \(2n-1-d_0\) XORs, and \(n\) persistent writes. A cumulative-source loader directly uses the endpoint parities: \(2n-d_0\) source reads, \(n-d_0\) XORs, and \(n\) persistent writes, without the temporary prefix array. Each also reads the \(2n\) endpoint words and installs the \(6n+R\) static words. Constructing the chosen static tables is preprocessing; searching for the chosen tree is discovery work. Both are additional to the listed per-value loading counts, and the search time is outside the implementation optimum.

After loading, either source can use the same tree and the same routines at identical costs. If the source-format array must also remain current, add one raw-bit toggle in the raw presentation, but \(n-j+1\) cumulative-bit toggles in the prefix presentation. Reconstructing the whole original word or all prefixes likewise has its own output and computation cost. This is the requested separation between identical attainable post-loading bounds and different end-to-end or sustaining costs.

## 8. Independent task: derive a monitor from a language specification

Choose the task without specifying a drawing:

> Starting with the empty word over \(\{a,b\}\), support `Append a`, `Append b`, and a separate read-only `Ask` request reporting whether the current word has avoided the factor `aba`. `Ask` is permitted after every history, including the empty history.

The source is the alphabet and forbidden-factor predicate, not a state graph. More generally, give a finite automaton or regular expression specifying a language \(K\). The reader processes append operations and separate current-membership queries, may retain finite dynamic state, and may not reread the previous word. Every remembered cursor, counter, cached prefix, or private reader memory is part of that state. An output emitted only during an append is not a substitute for the later `Ask` request.

### Theorem 5: residual discovery and an infinite-model guarantee

For every regular language supplied by an explicit finite automaton or regular expression, derive a finite directed diagram with one state for each distinct residual language

\[
K_w=\{v:wv\in K\}.
\tag{15}
\]

Its transitions and observation are

\[
K_w\xrightarrow{a}K_{wa},\qquad
\operatorname{accept}(K_w)\iff\epsilon\in K_w.
\tag{16}
\]

The construction is correct for every finite word, and its number of states is minimum over **all** deterministic append-only monitors supporting a separate current-membership query, with the same access restriction and counted persistent state.

Residuals and their derivatives are the classical construction studied by Brzozowski [R4]. Here the certificate and operational scope are made explicit.

**Construction and termination.** From an NFA with \(r\) states, construct its reachable subset automaton. There are at most \(2^r\) subsets. Partition these states by acceptance and refine until transitions respect every class. The process terminates and identifies exactly those states with the same future membership answers. A regular expression has an effective finite-automaton construction, so it gives the same terminating route. This need not be polynomial in the length of the original expression.

**Interpretation and soundness.** A derived vertex denotes the residual (15), and a pointer or highlighted-state handle records the current residual. The derivative identity \((K_w)_a=K_{wa}\) proves every append transition. The acceptance annotation proves the membership answer. Induction on the appended word establishes correctness for the infinite set \(\Sigma^*\).

**Lower bound.** If a monitor reaches the same entire persistent state after histories \(u,v\), it must give the same answers after every common continuation. Hence \(K_u=K_v\). Distinct residuals therefore require distinct persistent states in every competing monitor. The derived monitor attains the bound.

**Checkable rejection.** To disprove a budget of \(k\) states, exhibit \(k+1\) histories and, for every pair, a continuation whose original membership answers differ. The pigeonhole argument above rules out every \(k\)-state monitor, regardless of its graphical layout or state encoding. Positive language equivalence is checked by a finite product exploration between the original finite automaton and the proposed monitor. Reachable histories certify that no claimed derived state is redundant.

The number of states is an information bound, not a number of bits: \(r\) distinguishable states need \(\lceil\log_2r\rceil\) bits. The transition graph and its labels use additional static storage. A smaller graph drawing in area or a different compressed transition program is a different optimization problem.

### 8.1 Derived answer for `aba`

The four residual states can be interpreted by the longest suffix matching a proper prefix of `aba`, unless the forbidden factor has already appeared:

| State | A history reaching it | Accept? | Append `a` | Append `b` |
|---|---|---|---|---|
| \(r_0\) | \(\epsilon\) | Yes | \(r_1\) | \(r_0\) |
| \(r_1\) | `a` | Yes | \(r_1\) | \(r_2\) |
| \(r_2\) | `ab` | Yes | \(r_3\) | \(r_0\) |
| \(r_3\) | `aba` | No | \(r_3\) | \(r_3\) |

The graph is the output of the construction:

```mermaid
flowchart LR
  r0["r0: no matched suffix"] -->|a| r1["r1: suffix a"]
  r0 -->|b| r0
  r1 -->|a| r1
  r1 -->|b| r2["r2: suffix ab"]
  r2 -->|b| r0
  r2 -->|a| r3["r3: forbidden factor seen"]
  r3 -->|a or b| r3
```

The complete lower-bound certificate uses these distinguishing suffixes:

| Histories compared | Continuation | Why their original answers differ |
|---|---|---|
| \(\epsilon\), `a` | `ba` | `ba` avoids `aba`; `aba` does not |
| \(\epsilon\), `ab` | `a` | `a` avoids `aba`; `aba` does not |
| \(\epsilon\), `aba` | \(\epsilon\) | Only the first avoids `aba` |
| `a`, `ab` | `a` | `aa` avoids `aba`; `aba` does not |
| `a`, `aba` | \(\epsilon\) | Only the first avoids `aba` |
| `ab`, `aba` | \(\epsilon\) | Only the first avoids `aba` |

These six directly checkable distinctions exclude every three-state monitor. The certificate is not a failure to find one after enumerating short programs.

The executable `automaton_synth.py` handles every finite list of forbidden factors. It builds a prefix/suffix machine, removes unreachable states, and minimizes it. The independent `automaton_check.py` uses a different source construction: nondeterministically start a pattern match at each letter, retain all active proper-prefix matches, and retain a bit recording any completed forbidden factor. A finite product exploration checks all words, not just words up to a selected length. For `aba`, six reachable product states suffice; the minimum monitor has four states.

### 8.2 Operational costs and changed access

With a static indexed transition table and one persistent current-state handle, an append reads the handle and the selected transition, then writes the new handle: two word reads and one word write. A membership query reads the handle and its acceptance flag, then emits one answer bit. The named letter is already supplied as the request parameter; external request parsing and any edit acknowledgement are additional interface costs. The static table has \(r|\Sigma|\) destination entries and \(r\) acceptance annotations. Its addresses, labels, and initial construction are charged. The dynamic handle uses \(\lceil\log_2r\rceil\) bits; the word model also accommodates alphabet indices.

The graphical version can display the current-state mark and the selected labelled edge, but does not assume that locating a mark anywhere on a large sheet is free. Constant-time operation here follows from the explicit named-handle access primitive. A scanning-only reader has a different bound.

Loading an existing word requires processing its letters, unless a summary with a certified interpretation is already available. Forbidding rereads of old letters is part of the state lower bound. Permitting rereads introduces a time/memory tradeoff. Permitting arbitrary interior edits or deletion of the last letter changes the task; the residual state alone need not support those edits. For example, an absorbing rejection state forgets when the first forbidden factor appeared, so it cannot in general undo the last append without additional history.

## 9. Why arbitrary finite rules do not admit a total theorem

The finite-state guarantee in §8 requires an effective regular specification, such as an automaton or regular expression. A finite program deciding membership, even with a promise that its language is regular, is not enough for total discovery.

### Theorem 6: an undecidable one-state discovery problem

Given a machine \(M\), define a unary language by the following terminating membership rule:

\[
L_M=\{\epsilon\}\cup
\{0^{n+1}: M\text{ has not halted within }n\text{ simulated steps}\}.
\tag{17}
\]

Membership is computable by a bounded simulation. If \(M\) never halts, \(L_M=\{0\}^*\). If \(M\) halts, \(L_M\) is a finite, nonempty, proper initial segment of the unary words. In either case it is regular.

A complete one-state deterministic monitor with a separate `Ask` request has the same membership answer after every history, including the empty history. It therefore accepts either every unary word or none. Since \(\epsilon\in L_M\), a one-state monitor exists for (17) exactly when \(M\) never halts. A total algorithm deciding whether this budget is feasible would therefore decide nonhalting, and hence halting, which is impossible [R5]. The contradiction can also be obtained directly from the diagonal program that loops when a proposed halting decider predicts it will halt and halts when the decider predicts it will loop.

This obstruction is stronger than “the search might be expensive”: it rules out any total correct decision procedure for that input language. It also rules out a sound and complete recursively checkable finite positive-certificate system for these one-state instances, since such certificates would enumerate all nonhalting machines. By contrast, a halting run provides a negative witness here: the accepted empty word and a sufficiently long rejected unary word distinguish two necessary states.

The attained conditional results are therefore:

- arbitrary finite explicitly bounded task systems: total finite synthesis and checked rejection;
- all input sizes in the lattice and interval-parity classes: terminating structural discovery, with the stated complete optimality certificates;
- the infinite word model specified by an automaton, regular expression, or finite forbidden-factor list: total residual discovery and checked minimum state count;
- arbitrary finite-rule descriptions of an infinite model: no unrestricted total discovery theorem, even in the one-state control above.

An arbitrary real-valued graphic alphabet or an uncharged semantic oracle similarly violates the finite theorem's hypotheses. Neither is needed for its positive results.

## 10. Relation to the supplied baselines

The project sources were read at the exact commit named in the request. Their scope matters:

| Baseline | What it already establishes | What the present decision problem adds |
|---|---|---|
| [Q01: native composition and encodings][B1] | A structural distinction for specified presentations and composition mechanisms | The operational contract makes the costs of a new encoding, macro, and decoder explicit, rather than expecting native composition to be presentation-invariant |
| [Q97: observable separation][B2] | Complete separation/obstruction results in declared observable classes; the executable works with specified two-point profiles | Synthesis also chooses mutable summaries and edit routines, tracks history-dependent configurations, and certifies an inspection/change tradeoff |
| [Q98: transfer of realizations][B3] | Transport and obstruction principles for supplied realizations and maps | Discovery starts independently from each source; equal post-loading attainable regions require equality of admissible implementations and costs, not just semantic transport |
| [Algebraic discovery engine][B4] | Algebraically derived constructions, including lattice coordinates; its documented frontier compares emitted constructions | The lattice result is reproduced as a control, while the interval-summary theorem eliminates all redundant competitors and the finite kernel certifies rejection across all encodings in its contract |

The chain-coordinate theorem and residual-language theorem are not claimed as new mathematics. Nor is finite exhaustive synthesis claimed to discover a privileged visual language without assumptions. The decision settled beyond the supplied controls is concrete: **which derived observable summaries and maintained graphical state meet a specified reading/editing budget, with a complete proof when none do**, and which part of that verdict is invariant across presentation changes.

The four-bit parity instance demonstrates that decision. The inputs supply bits or cumulative parities and the same semantic task. Discovery derives a third organization and its procedures, chooses different organizations under different budgets, and certifies a complete frontier for a class larger than a fixed collection of examples.

## 11. Executable construction and independent evidence

### 11.1 Files and one-command replay

Extract `Q119-replay.zip` and run:

```bash
python3 replay.py
```

The replay uses only the Python standard library. It regenerates the small finite-cell, parity, and automaton certificates, checks them independently, checks the supplied larger parity witness, runs the source-table and poset lattice constructions, and exercises selected corrupted certificates. It writes `replay-results.json` with the observed results. It does not rerun the longer eight-bit discovery search unless explicitly requested.

The executable scopes are exact:

| Program | Admitted input and complete claim |
|---|---|
| `finite_synth.py` / `finite_check.py` | Any finite explicit deterministic task tables; faithful bounded binary-cell interpretations; read-only queries; adaptive constant-write editors; no post-loading source oracle; unrestricted immutable branching code |
| `q119_parity_synth.py` / `q119_parity_verify.py` | Any positive finite \(n\); interval summaries with explicit unshared route lists, including redundant summary graphs via Theorem 4; default mode certifies the full declared optimum or infeasibility. With no route budget, its dynamic frontier also covers arbitrary adaptive interval-summary readers |
| `lattice_witness.py` | Arbitrary finite posets and finite distributive join/meet tables; optimal chain dimension; source-bound chain/antichain and coordinate checks |
| `automaton_synth.py` / `automaton_check.py` | Any finite forbidden-factor list over a finite character alphabet; correctness on all words and minimum append-monitor state count |

The general graphical theorem in §3 additionally permits bounded labelled links, finite-precision geometry, mutable topology, bounded proof outputs, and fully charged code. The binary-cell implementation is a complete instance of that theorem, not an implementation of every graphical instruction palette. Likewise, the general regular-language construction is proved in §8; the provided language program implements its finite forbidden-factor subclass.

Positive certificate checking does not import the synthesis program for the finite-cell, parity, or automaton modules. The lattice certificate checker is a separate function that verifies source comparisons, a partition, and an antichain without invoking the matching procedure; the table checker independently recomputes the source irreducibles and checks coordinate operations.

### 11.2 Recorded results

| Control | Verified result |
|---|---|
| Two-bit finite-cell task, raw-like budget | Feasible; 16 source-state/request cases checked |
| Two-bit finite-cell task, prefix-like budget | Feasible; 16 source-state/request cases checked |
| Two-bit task, one query read and one edit write | Infeasible; all 24 faithful interpretations and 344 losing nodes checked |
| History-dependent finite-cell interpretation | Multiple configurations per semantic state accepted; all 12 cases checked |
| Three-bit interval summaries | All 16 trees checked; frontier \((1,3),(2,2),(3,1)\) |
| Four-bit interval summaries | All 125 trees checked; frontier \((1,4),(2,2),(4,1)\) |
| Four-bit raw and cumulative inputs | Each selected witness checked on all 16 source words, all 64 queries, and all 64 edits |
| Four-bit interval query/edit budget \((1,1)\) | Rejected by complete tree-cost certificate |
| Four-bit task with three dynamic bits | Rejected by \(2^3<2^4\), since all words are distinguished by prefix answers |
| Eight-bit derived hierarchy | Verified \((q,u)=(3,2)\) on 256 words, 2,048 queries, and 2,048 edits; witness only |
| Eight-ideal lattice | Dimension 2 from both source formats; join \((2,2)\), meet \((1,0)\) |
| Lattice implementation checks | Coordinate and operation checks on 408 naturally labelled posets of sizes 0 through 5 |
| Avoid-`aba` monitor | Minimum 4 states; six source-level distinctions and six reachable product states; budget 3 rejected |

The 408-poset run and exhaustive word-state runs test implementations. They are not substitutes for the all-size proofs. The language product check, in contrast, is itself a finite proof for **all** words, because it checks closure of the entire reachable product under every next letter.

The negative certificate checks reject omitted candidates, false cost records, invalid proof steps, and certificates supplied with a different original input. Each certificate is bound to its original specification by the module's declared raw-byte or canonical-serialization hash; independent semantic checks, not the hash alone, establish the claims. The lattice checker instead directly rechecks its supplied source tables or order relation.

### 11.3 Practical termination and proof status

The algorithms have finite mathematical search spaces under their contracts, but some have exponential or worse running time and certificate size. The replay programs have no configured model-size cutoff. Physical memory, time, and serialization limits remain implementation limits; a failure at such a limit is not reported as a certified mathematical rejection.

The finite-cell implementation removes irrelevant oversized probe budgets by a proved normalization and uses iterative search/check traversal. A read-only query never needs to read a cell twice. For an editor with \(C=2^m\) initial configurations, an informative read decreases the number of possible state/configuration pairs on its branch; writes do not increase it. Delete noninformative reads, leaving at most \(C-1\). Between reads, replace repeated constant writes to a cell by its final write. Hence budgets may be normalized to

\[
r_q\leftarrow\min(r_q,m),\qquad
r_u\leftarrow\min(r_u,C-1),\qquad
w_u\leftarrow\min(w_u,m(r_u+1)).
\tag{18}
\]

This preserves feasibility in the stated free-code probe model; it is not a normalization for arbitrary side-effecting source instructions. The checker independently applies the same mathematical bound when checking a negative proof, and checks positive programs against the original budgets.

The document gives mathematical proofs and executable finite certificates. It does not claim a proof-assistant formalization of every theorem.

## 12. Resolution of the requested obligations

| Obligation | Resolution |
|---|---|
| Independently derive marks, interpretation, and operations | Finite synthesis in §3; source-independent lattice, interval-summary, and residual constructions in §§6–8 |
| Do not supply the target drawing or visible compound step | Only the low-level palette and task/access contract are inputs; axes, summary topology, and residual transitions are derived |
| Replayable construction and original-input checker | Programs, input-bound certificates, and independent semantic checks in §11 |
| State semantic soundness | Invariant (1) and induction over all request histories |
| State resource/optimality transport hypotheses | Costed directional simulation (2)–(4); whole-class quantification; exact agreement of attainable post-loading regions |
| Charge preprocessing, caches, routes, decoder, and coordinates | Resource contract in §2; explicit lattice and parity loading/output/synchronization accounting |
| Handle asymmetric translations | Separate forward and reverse bounds; raw/prefix simulations in §§4 and 7 |
| Recover lattice dimension and handle changed tasks | Minimum width theorem, unrestricted embedding lower bound, source costs, and task changes in §6 |
| Derive a parity hierarchy and avoid overclaiming lower bounds | Whole interval-class tree reduction; complete frontier; separate arbitrary-encoding one-probe impossibility in §7 |
| Structurally different task and certified infeasibility | Language residual diagram and six continuation witnesses excluding three-state monitors in §8 |
| Nontrivial discovery guarantee at arbitrary finite size | Finite synthesis theorem; all-size structural algorithms; no arbitrary catalogue cutoff |
| Separate infinite models from finite instances | All-word regular-language theorem and arbitrary-rule undecidability in §§8–9 |
| Avoid impossible exact labelled invariance | Automorphism obstruction and cost-preserving orbit/set-valued alternatives in §5 |
| State what is settled beyond the baselines | Discovery of maintained summaries and a complete budget decision, with whole-class obstructions and precise transport scope in §10 |

Every requested control has a construction or a proved obstruction in its stated class. The exclusions are exact boundaries of the theorem, rather than unresolved search cases being presented as negative results.

## References

### Primary mathematical sources

- **[R1]** R. P. Dilworth, *A Decomposition Theorem for Partially Ordered Sets*, Annals of Mathematics 51 (1950), 161–166. Theorems 1.1 and 1.2. [Primary paper](https://mathweb.ucsd.edu/~asuk/dilworth.pdf).
- **[R2]** William T. Trotter, Jr., *A Note on Dilworth's Embedding Theorem*, Proceedings of the American Mathematical Society 52 (1975), 33–39. Includes the ideal-lattice dimension theorem and finite chain-capacity refinements. [Author-hosted paper](https://trotter.math.gatech.edu/papers/8.pdf).
- **[R3]** Peter M. Fenwick, *A New Data Structure for Cumulative Frequency Tables*, Software: Practice and Experience 24(3) (1994), 327–336. [Publisher record and abstract](https://onlinelibrary.wiley.com/doi/10.1002/spe.4380240306). The XOR instance and its explicit bounds are proved in §7.
- **[R4]** Janusz A. Brzozowski, *Derivatives of Regular Expressions*, Journal of the ACM 11(4) (1964), 481–494. [Primary paper](https://www.oilshell.org/archive/1964_JACM_Brzozowski.pdf). Sections 3–5 develop derivatives and state-diagram construction.
- **[R5]** A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, Proceedings of the London Mathematical Society, series 2, 42 (1936–1937), 230–265. [Primary paper](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf). The particular monitor-discovery reduction is proved in §9.

### Project baselines at the supplied commit

[B1]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/archive/docs/research/addressed/Q01.md
[B2]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/archive/docs/research/addressed/Q97.md
[B3]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/archive/docs/research/addressed/Q98.md
[B4]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/tools/engines/algebraic_carrier_discovery/README.md

- **[B1]** [Q01: Which presentation data distinguish native composition from encoding?][B1]
- **[B2]** [Q97: General Theory of Canonical Carrier & Representation Discovery][B2]
- **[B3]** [Q98: Genuine Interior Unification of Diagrammatic Realizability vs. Provable Limits of Non-Collapse][B3]
- **[B4]** [Algebraic discovery engine: documented construction families and frontier scope][B4]
