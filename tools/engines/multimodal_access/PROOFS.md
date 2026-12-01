# Q88 · Multi-modality warrant, exact reading cost, and synchronized editing

These statements concern a finite mathematical subject, specified queries, permitted operations, and legal edits. “Visual”, “sequential”, and “coarse” name the three access rules below. A unit of cost is one charged operation under its rule. The proofs use no assumption about people, perception times, color discrimination, physical tactile displays, or assistive technology. The input and certificate conventions are specified in [SCHEMA.md](SCHEMA.md). The antecedents are the project's [Q58 grounded spatial reader](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q58.md) and [Q73 bidirectional lens](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b3efee3/archive/docs/research/addressed/Q73.md). All proofs used here follow below.

## 1. States, task invocations, and effective observations

Let $S$ be a nonempty finite set of legal assignments, $Q$ a finite list of known task IDs, and $T_q:S\to A_q$ the answer map for task $q$. Set $T(s)=(T_q(s))_{q\in Q}$. At the start of an invocation, the reader knows $q$ and must deduce its answer for the unknown assignment $s$. Each legal layout $\ell\in L$ renders an attribute table $\Phi_\ell(s)$ indexed by entity ID. All assignments in $S$ are admissible for every $\ell$. Modality $m$ projects the table by $\pi_m$ and permits an ordered finite catalogue $P_{m,\ell}$ of deterministic calls. Its effective signature is

$$
O_{m,\ell}(s)=\bigl(p(\pi_m(\Phi_\ell(s)))\bigr)_{p\in P_{m,\ell}} .
$$

Here and below mathematical formulas apply equally to original and repaired attributes when the choice is fixed. A call's selectors are fixed before the assignment is read. The adaptive choice of **which** call to make may depend on earlier results. Internal computation on those results costs zero. A read never changes the assignment.

| Reader | Available information in one call | Cost |
|---|---|---|
| Visual | One declared scalar attribute or one grounded spatial predicate on selected entities. Predicates include comparison of coordinates, equal ordinates, equality of hue, collinearity, and inclusion in a specified closed rectangle. | 1 per call, independent of the number of selected entities |
| Sequential | One declared scalar attribute at the current site of a known finite ordered rooted accessibility tree. The initial site is the root. Moving through a site returns no attribute. | Read, parent, first child, next sibling, and previous sibling cost 1 each. Selecting child of zero-based index $j$ costs $j+1$. |
| Coarse | The layout's visual catalogue evaluated **after** hue merger and rational quantization. Hue maps red and green to the same symbol. Grid maps $x,y$ separately by $z\mapsto\lfloor z/\varepsilon\rfloor$, $\varepsilon>0$. Numbers and shape codes survive. | 1 per projected call |

The audit also evaluates hue alone, grid alone, and neither. The geometry is evaluated in the actual projected coordinates. Projection changes the truth of predicates in general. One parallel call returns the result of its selected predicate, not the complete list of catalogue results. The separate structured editing views in §4 carry additional information outside these reading rules.

A reader is a deterministic finite decision tree correct on all possible assignments. Define $d_{m,\ell}(q)$ as the minimum worst-case path cost, with $+\infty$ when no such reader exists. The suite coordinate is $C_m(\ell)=\sum_{q\in Q}d_{m,\ell}(q)$. Each term starts afresh, with no retained answers or cursor position from another invocation. In particular a sum of seven independent challenge costs and a single joint decision tree returning seven answers are different quantities.

### Proposition 1. Exact cost recurrence

Let $B\subseteq S$ be the current nonempty set of possible assignments. Let $u$ be the current site. Each sequential call $p$ has a site $u_p$. Write $D(u,u_p)$ for the directed shortest navigation cost, and $B_{p,y}=\{s\in B:p(s)=y\}$, absorbing rendering and projection into $p(s)$. For visual and coarse calls use a single dummy site with distance zero. The value for task $q$ is

$$
V_q(B,u)=
\begin{cases}
0 & T_q\text{ is constant on }B,\\
\displaystyle\min_{p\text{ informative on }B}
\left[D(u,u_p)+1+\max_{y:B_{p,y}\ne\varnothing}V_q(B_{p,y},u_p)\right]
&\text{otherwise}.
\end{cases}
$$

Informative means at least two nonempty outcome classes. The minimum of an empty set is $+\infty$. Infinity propagates through a maximum and through addition. The root value $V_q(S,\mathrm{root})$ equals $d_{m,\ell}(q)$.

**Proof.** On homogeneous $B$ returning the common answer costs zero. On other $B$, any correct finite tree must eventually perform an informative read. Before the first such read, each move and read has a predetermined outcome on $B$. Every state follows the same prefix. Replace that prefix by a shortest path to the informative read's site and perform the read there. The resulting belief, cursor, and available continuation agree with the original branch because the reader can reconstruct the deleted constant outputs. The original prefix costs at least $D(u,u_p)+1$. Each nonempty successor has strictly fewer states. By induction on $|B|$, the continuation costs at least its indicated value in the worst case. Conversely, move along a shortest path, pay one for the minimizing call, and follow an optimal child for its actual result. If no choice has all children finite, no correct finite tree exists by the lower bound. The tree is connected by parent and first/indexed-child moves, so every needed shortest path exists. This proves the recurrence and its attainment in every finite case. ∎

### Simultaneous exactness and optimality for any finite suite

Restrict the choice to a specified feasible set $F\subseteq L$. Let $W_m$ be the layouts giving a correct finite reader for all requested tasks of modality $m$. All modalities can use the same warranted layout exactly when $F\cap\bigcap_m W_m\ne\varnothing$. To require both warrant and coordinate-wise optimum, form $M_m=\arg\min_{\ell\in F} C_m(\ell)$. The solution set is $F\cap\bigcap_m(W_m\cap M_m)$. If the optimization problem instead permits only jointly warranted candidates, take $F=L\cap\bigcap_m W_m$ before computing the minima. These formulas follow by expanding membership and the definition of a minimum. For a nonempty finite family of jointly warranted layouts, componentwise dominance with at least one strict inequality defines the Pareto front exactly as the layouts with no dominator. A Pareto layout need not belong to every $M_m$, as the next theorem proves.

## 2. Theorem 1. Strict cost inversion on Boolean lattices

Fix $n\ge 2$. The subject is the Boolean lattice $2^{[n]}$ under inclusion. Its unknown element is $X$, with $x_i=1$ iff $i\in X$. For each nonempty $R\subseteq[n]$, task $T_R(X)$ asks whether $R\subseteq X$, equivalently whether every selected membership bit is one. Each task is nonconstant, since it separates $X=[n]$ from $X=[n]\setminus\{i\}$ for any $i\in R$.

Compare exactly two jointly warranted layouts after synthesis. Both have a fixed reference at ordinate 1, one marker for each $i$, scalar numeric/shape reads, and one grounded `same_y` call for each nonempty $R$, selecting the reference and exactly the markers in $R$. Scalar calls read at most one membership bit. At least one available scalar encoding per bit survives the joint projection. In $A$ the marker ordinates are $x_i$. In $B$ all marker ordinates are 0. Both layouts use $\varepsilon=2$. All projected marker ordinates and the projected reference ordinate are 0. The sequential access path in $A$ is root, pad 1, bit 1, pad 2, bit 2, through pad $n$, bit $n$. The path in $B$ is root, bit 1, bit 2, through bit $n$. Every edge has length one in each direction and each scalar read costs one. No site yields another site's bit. The three-bit declaration names these layouts `height_grid` and `numeric_outline`. Initial shapes are all 0. Layout $A$ has null numeric annotations. Only the marker's shape then reveals its bit after joint projection. Each of its three candidates must therefore be selected, since omitting one identifies states differing in just that bit. Layout $B$ stores each bit in the corresponding numeric annotation and needs the empty repair. The construction extends by the same rules to every $n$. [World 1 declaration](worlds/world1_boolean_lattice.json)

Write $k=\lvert R\rvert$, $j=\max R$. Then the **optimal worst-case** cost of each task is

| Layout | Full visual | Sequential | Coarse |
|---|---:|---:|---:|
| $A$ | $1$ | $2j+k$ | $k$ |
| $B$ | $k$ | $j+k$ | $k$ |

**Proof.** In $A$ on the full visual scene, one equality-of-ordinates test with the reference succeeds exactly if each $x_i=1$ for $i\in R$. A nonconstant answer requires at least one read. In $B$, every unprojected alignment test is false, and in either coarse scene every alignment test is true. Consider the all-ones assignment. If an algorithm on this assignment never makes a scalar read depending on $x_i$, changing just $x_i$ preserves all results along its run. Induction on the adaptive transcript then gives the same output. For $i\in R$ the changed assignment has the opposite answer. Hence each of the $k$ selected bits must be read in the scalar-only cases. Reading those bits attains the lower bound. For sequential access the same argument forces $k$ scalar reads and requires reaching bit $j$. Its path depth is $2j$ or $j$, respectively. Moves and reads are charged separately. A single forward pass to bit $j$, reading selected sites on the way, attains each sum. ∎

Let $a_n=\sum_{\varnothing\ne R}\max R$ and $b_n=\sum_{\varnothing\ne R}|R|$. There are $2^{j-1}$ choices of $R$ with maximum $j$, and each bit belongs to $2^{n-1}$ subsets. Hence

$$
a_n=\sum_{j=1}^n j2^{j-1}=(n-1)2^n+1,\qquad b_n=n2^{n-1}.
$$

The formula for $a_n$ holds at $n=1$ and its increment at $n$ equals $n2^{n-1}$. Summing the exact table gives
$$
C(A)=(2^n-1,\,2a_n+b_n,\,b_n),\qquad
C(B)=(b_n,\,a_n+b_n,\,b_n).
$$
Since $b_n-(2^n-1)=(n-2)2^{n-1}+1>0$ and $a_n>0$, $A$ is the unique visual minimizer and $B$ the unique sequential minimizer. Both minimize coarse cost. The simultaneous minimizer set is empty and the Pareto front is exactly $\{A,B\}$.

At $n=3$, each cell below is $(d_{\rm vis},d_{\rm seq},d_{\rm coarse})$. This order of rows is mathematical and independent of declaration order.

| $R$ | $A$ | $B$ |
|---|---|---|
| $\{1\}$ | (1,3,1) | (1,2,1) |
| $\{2\}$ | (1,5,1) | (1,3,1) |
| $\{3\}$ | (1,7,1) | (1,4,1) |
| $\{1,2\}$ | (1,6,2) | (2,4,2) |
| $\{1,3\}$ | (1,8,2) | (2,5,2) |
| $\{2,3\}$ | (1,8,2) | (2,5,2) |
| $\{1,2,3\}$ | (1,9,3) | (3,6,3) |
| **Sum** | **(7,46,12)** | **(12,29,12)** |

The strict conclusion quantifies over the stated feasible family. Allowing a third layout with $A$'s visual geometry and $B$'s access path would change that optimization problem. Raw layouts serve as projection controls. The Pareto comparison uses one synthesized result per declared layout.

## 3. Theorem 2. Exact warrant after projection and sharp redundancy bounds

For any map $f:S\to D$, write $\ker f=\{(s,t)\in S^2:f(s)=f(t)\}$. A modality warrants a task tuple if there exists an exact reader for each task. Let $\Omega$ send an already projected scene to the ordered tuple of its catalogue outputs. Then the following are equivalent.

1. Every task admits an exact reader of finite worst-case cost.
2. $T=d\circ O$ for a function $d:O(S)\to\prod_q A_q$.
3. $\ker O\subseteq\ker T$, where $O=\Omega\circ\pi\circ\Phi$.

**Proof.** If $O(s)=O(t)$, every permissible call gives the same result on $s$ and $t$. Navigation is state-independent. Induction on the transcript makes every adaptive reader choose identical operations and return the same answer. This proves (1) implies (3). Under (3), assign to each realized signature the task tuple of any state in its fiber. All such choices give the same tuple, proving (2). Under (2), read all calls and apply $d$, then return the requested coordinate. The catalogue is finite, calls are repeatable, and every sequential site can be reached and revisited, so this is a finite correct reader. ∎

**Raw scene criterion.** Equality of raw projected scenes implies equality of observable signatures. Thus $\ker(\pi\circ\Phi)\subseteq\ker T$ is necessary. It is sufficient when the permitted calls separate the realized projected scenes, or when $\pi$ already returns the complete effective signature. For a counterexample without these conditions, take $S=\{0,1\}$, $T(s)=s$, and emit a point at ordinate $s$. Permit only reading its constant hue. The raw scene distinguishes both states and the permitted read distinguishes neither. In general, evaluate both full and projected catalogues directly. For example, allow only an equality-of-ordinates query. The ordinate pairs $(0,1/2)$ and $(0,2)$ both give false natively. After quantization with $\varepsilon=1$ their answers are respectively true and false. Restricted pre- and post-projection catalogues can therefore induce different distinctions even though the raw projection is a function.

**Cue validity.** A cue with probe $p$, task $q$, and proposed answer $a$ asserts the implication $p(s)=\mathrm{true}\Rightarrow T_q(s)=a$. It is sound precisely if its true set is a subset of the corresponding answer fiber. A mixed-answer observation class proves ambiguity. A state in that class satisfying the cue and falsifying its conclusion proves deception for that particular rule. A decoder that reports uncertainty on mixed classes can avoid false assertions without providing exact answers.

**Concrete grid deception.** Even after all bits are recoverable from other scalar channels in lattice layout $A$, the claim “marker 1 has the same ordinate as the reference implies $1\in X$” is valid on full scenes and false after the grid projection. At $X=\varnothing$ marker 1 has ordinate 0 and the reference has ordinate 1. Both project to 0. This example distinguishes restoration of task warrant from repair of every transported cue implication.

### Orthogonal recovery

Suppose an additional readable signature $H:S\to K$ survives the projection and the old signature $O$ remains available. Then
$$
\ker(O,H)=\ker O\cap\ker H,\qquad
\text{task warrant}\ \Longleftrightarrow\ \ker O\cap\ker H\subseteq\ker T .
$$
Indeed, equality of ordered pairs is equality of both entries. Apply Theorem 2. Complete state recovery requires equality to $\Delta_S=\{(s,s):s\in S\}$. Task recovery can be strictly weaker. For $S=\{0,1\}^2$, constant $O$, and $H=T$ equal to the first bit, states differing only in the second bit can be identified. “Orthogonal” here means that for every pair colliding in $O$ with different task answers, some surviving redundant read separates that pair.

A declaration can **replace** an existing shape value. If the replaced value varied, the new signature need not include the old signature. The intersection formula applies to the preserved observations together with the new reads. The implementation checks the actual new signature for each candidate subset, so it also handles this replacement case.

**Sharp alphabet size for one reader.** Suppose the designer can assign an arbitrary surviving readable symbol from an alphabet of size $k$ at each state, without disturbing $O$. Set
$$
r=\max_{z\in O(S)}\bigl|\{T(s):O(s)=z\}\bigr| .
$$
Such a channel exists exactly if $k\ge r$. For necessity, take a fiber achieving the maximum and choose one state for each distinct answer tuple. If $k<r$, two of these states must receive the same symbol, and the augmented signature cannot distinguish their answers. For sufficiency, index the distinct answer tuples in each fiber by $1,\dots,r_z$ and encode the local index. Given the old signature and index, the answer tuple is unique. Symbols can be reused in different fibers. This existence theorem allows arbitrary codes. In the compiler, the legal shapes form a finite candidate list, so exhaustive subset evaluation gives the exact minimum number of chosen candidates and all minimizers within that list.

**One code for multiple readers.** Suppose the same symbol must give each reader independent access to its task map $T_m$. Form the finite undirected graph on $S$ with an edge $st$ if some reader has $O_m(s)=O_m(t)$ and $T_m(s)\ne T_m(t)$. A common $k$-symbol code exists exactly if this graph has a proper coloring with $k$ colors. Every edge must receive different endpoint symbols, by the kernel criterion for its reader. Conversely that inequality on all edges prevents every task-separating collision for each reader. The least $k$ is thus the graph's chromatic number. For a single reader, distinct observation fibers are disjoint and its per-fiber construction above attains $r$. For three states with identity task and three readers that each merge a different pair while distinguishing the third state, the conflict graph is a triangle. Each reader separately needs two symbols, but no common two-symbol code exists. Three symbols suffice by assigning one to each state.

**Independent and collaborative warrant.** A joint transcript of readers on the same unchanged assignment has signature $(O_1,\ldots,O_k)$ and kernel $\bigcap_m\ker O_m$. Apply Theorem 2 to that signature if the readers may pool all their outputs. Independent access requires the inclusion for every reader separately. For example, take two independent bits $(a,b)$ and three binary readers returning respectively $a$, $b$, and $a\mathbin{\mathrm{xor}}b$. Each kernel makes a different pairing of the four states, so they are pairwise incomparable under inclusion. For the identity task no individual reader suffices. The first two readers jointly know both bits. A reader knowing either bit and a reader knowing the parity can recover the other bit by XOR. With distinct task sets, apply the inclusion separately to each reader's requested tuple $T_m$. The joint model permits free communication of probe outputs.

### World 2. A triangle with three independently active edges

Let $e_1,e_2,e_3$ be the edges of a triangle, and $x_i$ the activity bit of $e_i$. All eight subgraphs are legal. Distinct edge IDs retain their endpoint incidence when an activity bit changes. The task family includes individual edge activity, so its joint answers distinguish all eight assignments. Reading the three independently encoded edge bits gives every declared graph task by evaluation on the reconstructed subgraph.

In the declaration the activity bits in order are $(a,b,c)$ for edges $(p,q),(q,r),(p,r)$. For example, the connectivity task from $p$ to $r$ is $c\lor(a\land b)$, because the only simple paths are the direct edge and the two-edge path via $q$. The degree law follows since $(a+c)+(a+b)+(b+c)=2(a+b+c)$. The two concrete controls are as follows.

| Original layout | Native evidence | Exact failure |
|---|---|---|
| `hue_graph` | Edge hue is red iff its bit is 1 and green iff its bit is 0. The cue `equal_hue_ab` implies $a=b$. | The hue merger makes the cue true at $(0,1,0)$, where $a=b$ is false. This is state index 2, the first false implication. All other raw scene fields are fixed, so the hue-only and joint-projection observations coincide on all eight assignments. |
| `fine_position` | Edge ordinates are $a/4$, $2+b/4$, $2+c/4$ respectively. The reference ordinate is 0. Equality of edge $a$'s ordinate to the reference implies $a=0$. | With $\varepsilon=1$, the three projected ordinates are always $0,2,2$. At $(1,0,0)$, index 4, the equality holds but $a=0$ fails. All other raw scene fields are fixed, so the grid-only and joint-projection observations coincide on all eight assignments. |

For both layouts, the empty subgraph and the subgraph with edge $a$ alone, indices 0 and 4, have the same joint-projected raw signature and opposite `on_a` answers. Since the task tuple distinguishes all eight states, each constant-signature case yields exactly $\binom{8}{2}=28$ unordered task-separating pairs. Each unprojected layout recovers all three bits by its own scalar fields. [World 2 declaration](worlds/world2_colored_triangle.json)

With one readable binary shape per edge, choosing its bit as the shape code makes the vector of the three shape reads injective on the eight assignments. The visual and coarse catalogues can read each shape and all sequential bit sites are reachable. This supplies a single exact encoding for the three readers, regardless of whether the original cue implication is still sound. For a collapsed layout in which every other projected observation is constant and the candidate at $e_i$ depends only on $x_i$, omitting that shape leaves the pair differing only at $x_i$ indistinguishable. Consequently all three such candidates are necessary in that layout. Equivalently, an unrestricted single new symbol for one single old signature would need at least eight values by the alphabet bound. These are separate units of redundancy: number of binary candidate sites and number of values at a single site.

## 4. Theorem 3. A synchronized structured-view isomorphism

Fix a subject and one layout. For each legal assignment $s$, the semantics specify ordered entity records, ordered witness records, and the list $A_s$ of IDs whose action guards hold. Entity and witness incidence are ordered lists of entity IDs. An inactive witness retains its ID, incidence, and payload with a false activity flag. A legal action has a source, a target $\delta(s,a)$ computed by simultaneous updates, and a list of witness IDs. Two different action IDs remain different even if their source and target agree. Declared laws assert independently evaluated Boolean expressions for every legal state. A witness record’s kind, activity predicate, value expression and incidence specify the evidence the schema can check. A new mathematical claim carried only by a prose label has no validity certificate under this schema.

Let $E_V:S\to V$ emit the full visual editing records and $E_L:S\to L'$ emit the corresponding structured linear tree. $V$ and $L'$ are their images over legal assignments, not arbitrary SVG strings or arbitrary user-edited trees. Each view has a decoder $D_i$ satisfying $D_i E_i=\mathrm{id}_S$ and $E_iD_i=\mathrm{id}$ on its image. Context names the world, layout, index, and exact variable values, making the state decode unambiguous. Require also the following identities, which can be checked on finite data.

1. Each visual entity ID corresponds bijectively to a linear entity ID, preserving semantic values, labels, kinds, and incidence in order. Each witness ID corresponds bijectively, preserving kind, label, active flag, value, and its ordered list of incident entity IDs under the entity bijection.
2. At each $v=E_V(s)$ there is a bijection $b_v$ from enabled visual action IDs to enabled linear action IDs at $E_L(s)$. It preserves the action's label and witness list under the witness bijection, and the source and target under state translation.
3. Both views compute the task named by $q$ on their decoded assignment. Each emitted action must agree with the mathematical guard and update. Merely comparing two emitted copies of a wrong value would not establish this property.

Then $\beta=E_LD_V$ is a bijection, preserves all named data and task answers, and commutes with legal edits. Moreover
$$
\mathrm{get}(v)=\beta(v),\qquad
\mathrm{put}(v,\ell')=\beta^{-1}(\ell')
$$
defines a total lens on the legal full views.

**Proof.** The inverse is $E_VD_L$ by the displayed decoder identities. In this schema the forward record transformation keeps the context and access tree, creates the entity/witness/action sections in order, uses each old ID as the corresponding leaf key, and stores the remaining fields unchanged. Its inverse reads each typed section in order, recovers the ID from the leaf key, and reunites it with the fields. These operations are mutual inverses on their stated domains. Consequently the ID bijections are the identities on typed IDs and preserve all ordered incidence lists, values and witness flags. For $a\in A_s$ both executions produce the view of the same assignment $\delta(s,a)$, by guard and update verification. Hence
$$
\beta(\delta_V(v,a))
=\beta(E_V(\delta(s,a)))
=E_L(\delta(s,a))
=\delta_L(\beta(v),b_v(a)).
$$
Induction extends this equality to every finite legal edit sequence. For each task,
$$
\mathrm{Ans}_V(v,q)=T_q(D_V(v))
=T_q(D_L(\beta(v)))=\mathrm{Ans}_L(\beta(v),q).
$$
Finally, GetPut gives $\mathrm{put}(v,\mathrm{get}(v))=\beta^{-1}\beta(v)=v$. PutGet gives $\mathrm{get}(\mathrm{put}(v,\ell'))=\beta\beta^{-1}(\ell')=\ell'$. PutPut gives $\mathrm{put}(\mathrm{put}(v,\ell_1),\ell_2)=\beta^{-1}(\ell_2)=\mathrm{put}(v,\ell_2)$. ∎

**Why require the inverse?** For any total lens $g:X\to Y$, $p:X\times Y\to X$ on nonempty sets, the three laws imply a constant-complement decomposition. Choose $y_0\in Y$, let $K=g^{-1}(y_0)$, and set $F(x)=(g(x),p(x,y_0))$, $G(y,k)=p(k,y)$. PutGet gives $p(x,y_0)\in K$. By PutPut and GetPut, $GF(x)=p(p(x,y_0),g(x))=p(x,g(x))=x$. For $k\in K$, $FG(y,k)=(y,p(p(k,y),y_0))=(y,p(k,y_0))=(y,k)$. Thus $g$ is the first projection under $X\cong Y\times K$. Conversely, first projection and replacement of just the first entry satisfy the three laws by substitution for any nonempty $K$. The laws alone allow $|K|>1$ and impose no condition on ordered witness incidence or labelled transitions. For example, swapping two same-endpoint witness labels in just one view need not alter a single lens-table entry.

**Which edits are bijective?** At each state, each enabled action ID has a distinct exact anchor and no-op has its own distinct anchor. The declared D2 choice minimizes squared distance to these anchors after integer SVG-coordinate quantization. A tie rejects and leaves state unchanged. At an anchor its own squared distance is zero and all the other distances are positive, so each legal ID and no-op has at least one exact pointer realization. Quotient accepted pointer positions by equality of their selected ID. Mapping an equivalence class to its ID is injective by definition and surjective by the anchor argument. The keyboard action selector uses those same enabled IDs. No-op is a distinguished presentation command. Ties and out-of-domain IDs reject. This is the precise sense of the cross-pane action correspondence. Raw pointer movements and keyboard event sequences can have very different multiplicities.

Focus is also typed. At state $s$, each entity, witness, or enabled action has a focus ID in both panes. Pairing equal focus IDs extends the state bijection to every pair $(s,f)$ with legal focus $f$. Changing focus to any permitted ID and then translating agrees with translating first and choosing the same ID. If a mathematical edit disables the focused action, the two panes must apply the same focus-retention or replacement rule on the resulting list. A sequential reader's charged tree moves in §1 are a different operation from editing-interface focus traversal. Presentation toggles alter the rendered viewport, not the underlying assignment. A projected viewport can be task-ambiguous at the very same state where the two **full** editing records are isomorphic.

### World 3. Two completed proofs with the same endpoint

The directed diamond has paths $s\to x\to t$ and $s\to y\to t$. The file orders each assignment as $(h,r)$ with phase $h\in\{0,1,2\}$ and route $r\in\{0,1\}$, with $r=0$ at phase 0. Its five legal indices and ordered summary $H(h,r)=(h,\mathrm{endpoint}(h,r))$ are

| Index | $(h,r)$ | Summary | Active witnesses |
|---:|---|---|---|
| 0 | (0,0) | (0,s) | none |
| 1 | (1,0) | (1,x) | `prefix_left` |
| 2 | (1,1) | (1,y) | `prefix_right` |
| 3 | (2,0) | (2,t) | `prefix_left`, `proof_left` |
| 4 | (2,1) | (2,t) | `prefix_right`, `proof_right` |

The incidence list for `proof_left` is $(s,sx,x,xt,t)$ and that for `proof_right` is $(s,sy,y,yt,t)$, alternating vertices and edges in directed path order. The `switch` action exchanges indices 3 and 4, leaving the endpoint fixed and changing the active proof. At index 1, both `undo` and `reset` lead to index 0, yet their action IDs remain distinct. The guarded `begin_left`, `begin_right`, `extend`, `undo`, `switch`, and `reset` edits are exactly those defined by the legal source assignments in the declaration. [World 3 declaration](worlds/world3_diamond_proofs.json)

The only pair with equal summaries is $(3,4)$. Their six task answers in declared order are $(t,\mathrm{true},0,\mathrm{true},\mathrm{false},2)$ and $(t,\mathrm{true},1,\mathrm{false},\mathrm{true},2)$ respectively. Thus `branch`, `left_proof`, and `right_proof` separate the pair, and all four witness IDs change activity. The kernel inclusion fails, so no inverse can return both full proofs from this one summary. For the narrower endpoint task, second projection of $H$ gives an exact decoder. Its four fibers have sizes $1,1,1,2$. A total lens for this five-state summary would contradict the equal-fiber consequence of the complement proof. Restricting the domain to the two completed proofs alone makes its summary constant. Retaining the old state as the put now satisfies all three laws, but the summary still identifies distinct routes.

## 5. Effective finite verification and its boundary

Enumeration terminates for every well-formed declaration because its variable domains, layout list, candidate lists, probe catalogues, task list, trees, and action alphabet are finite. Each expression is evaluated by recursion on a finite syntax tree. For each layout and candidate subset, enumerate states and realized observation tuples. Comparing the task answers of every equal-signature pair implements Theorem 2. Scanning all subsets certifies existence, minimum cardinality, and every tie within the declared candidate family. For each selected repair, the recurrence of §1 visits at most $(2^{|S|}-1)|U|$ nonempty belief/site pairs per task for a tree with sites $U$. Each informative read strictly reduces belief cardinality. Checking all triples of legal views suffices for PutPut, all pairs suffice for PutGet and put-table agreement, and enumeration of enabled labelled actions suffices for one-step commutation. The induction in §4 then supplies all finite traces. Comparing every pair of layout vectors computes the exact Pareto front from its definition. These proofs establish decidability and exactness on the declared finite domains without a claim of tractability.

The restriction to explicit finite domains matters even for total computable observation maps. In an extension with $S=\mathbb N$, let $O$ be constant. For a program $P$ with fixed input define $T_P(n)=1$ if $P$ halts in strictly fewer than $n$ steps, and 0 otherwise. This function is total and computable by bounded simulation. If $P$ never halts, $T_P$ is constantly 0 and the kernel inclusion holds. If $P$ halts after $k$ steps, $T_P(0)=0$ and $T_P(k+1)=1$, so the inclusion fails. A general decision procedure for warrant on such extensions would decide halting by negating its answer. For completeness, a halting decider would let a program on code $e$ loop if the decider says that program $e$ halts on input $e$, and halt otherwise. Running this new program on its own code contradicts either answer. This boundary concerns the stated infinite extension. The finite compiler has no unbounded simulation primitive.
