# Q169 — Deriving placements and admissible paths from native rules

## Resolution and scope

The request is resolved for an unbounded class of **finite prerequisite systems with reversible unit moves, optionally restricted by finite forbidden histories**. The input is a prerequisite DAG and a list of forbidden state words. It supplies neither a placement nor a distance table nor a list of all native states or route answers.

The construction derives:

1. An implicit cubical space from the native independent moves, with exact meanings for its vertices and fractional positions.
2. An exact planar drawing whenever the prerequisite order partitions into two chains. A minimum chain partition is computed from the source.
3. Native shortest-route witnesses, native intermediate states, and certificates rejecting an invalid state, an invalid proposed route, or a waypoint on a globally shortest route.
4. A directed history lift when the endpoint alone does not determine the legal continuations. Its minimal necessary distinctions are characterized exactly.
5. An actual interactive drawing, source changes, independently checkable route and absence certificates, and executable audits.

The geometry is not uniquely forced by the discrete subject. The derived space gives fractional positions a justified independent-progress interpretation. A different space with a different explicit decoder can answer some of the same questions. The proofs below identify exactly what each interpretation promises.

**Files.** `Q169-explorer.html` is the offline interactive drawing. `q169_core.py` is the exact Python implementation and certificate checker. `reproduce.py` rebuilds the examples and runs the audits. `figures/` supplies the three figures used here. The complete directory is distributed as `Q169-evidence.zip`.

## 1. Begin with the native subject

Let $P$ be a finite set of $n$ named events. A directed acyclic graph with $m$ edges specifies prerequisites: an edge $p\to q$ means that $p$ must be present whenever $q$ is present. Write $p<q$ for its transitive closure.

A **native state** is a subset $I\subseteq P$ satisfying

\[
q\in I,\ p<q\quad\Longrightarrow\quad p\in I.
\tag{1}
\]

Thus native states are order ideals. A native move adds or removes exactly one event and preserves (1). Every move costs one. A native history is a finite sequence of states joined by such moves. In the unrestricted subject every such history is legal.

Optionally supply a finite set $F$ of forbidden consecutive state words, each of length at least two. A history is legal when it has no word in $F$ as a consecutive subsequence. State names in $F$ are $n$-bit strings in the supplied event order. These words may be a small part of an exponentially larger state space. This law is prefix closed and permits every singleton native start. A query may also supply an already executed legal prefix; the continuation starts with that prefix's memory.

**Geometry already present in the source.** Event membership supplies natural Boolean coordinates, and the move law determines a labelled transition graph and its unit costs. The source does not supply its potentially exponential vertex list, any continuous interpolation, a planar chart, or a rule for joining histories after forgetting their prefixes. The work below derives those additional structures and their exact limits. This is a structured growing class, not a claim to discover coordinates from every opaque mathematical specification.

The reader asks one of the following precise questions:

- Produce a legal route from a selected native state $I$ to a selected native state $J$.
- Produce a shortest such route, or a shortest route required to visit a selected native state $W$.
- Decide whether **some globally shortest** $I$-to-$J$ route visits $W$.
- Produce the native state after exactly $k$ moves on a returned shortest route.
- Check a proposed finite route, or explain why a proposed position is not native.

For the unrestricted subject all valid states are mutually reachable. Its substantive negative answers concern invalid positions, inadmissible prescribed steps, and shortest-route waypoint requirements. Forbidden histories can additionally make a target unreachable.

These are mathematical guarantees, not claims about measured human reading speed. The display model and inspection cost are stated in §9.

## 2. Derive the space from independent moves

### 2.1 From a native commutation test to cubes

At a native state, a set of distinct coordinate changes is independently executable if **every ordering of every subset** is legal and reaches the same native subset. A two-event example gives four native states and both orders of two moves. Attach a square to those four states. Apply the same rule to larger independently executable sets and identify equal faces.

For prerequisite ideals this construction has the following direct description:

\[
K(P)=\left\{x\in[0,1]^P:
p<q\Longrightarrow\bigl(x_q=0\ \lor\ x_p=1\bigr)\right\}.
\tag{2}
\]

It is enough to test the original DAG edges in (2). Along a prerequisite path, positivity at its final event forces every preceding coordinate to equal one.

This is the no-conflict case of the order-ideal cube construction described by Ardila, Owen and Sullivant [AOS, Definition 2.3 and Theorem 2.5]. Their CAT(0) statement uses Euclidean metrics on individual cubes. **Here every cube uses the $\ell_1$ metric**, because the native cost counts individual changes. We do not import their unique-geodesic conclusion into this metric.

For $x\in K(P)$, define

\[
I_x=\{p:x_p=1\},\qquad A_x=\{p:0<x_p<1\}.
\]

**Lemma 1.** $I_x$ is an ideal; $A_x$ is an antichain; every strict prerequisite of an event in $A_x$ belongs to $I_x$. The vertices of the smallest cube whose relative interior includes $x$ are exactly

\[
I_x\cup S\qquad(S\subseteq A_x).
\tag{3}
\]

**Proof.** A positive coordinate forces each prerequisite to be one. Two fractional comparable coordinates would violate this implication. Adding any subset of $A_x$ to $I_x$ therefore preserves all prerequisites. Conversely, a cube of independently varying coordinates cannot vary two comparable events: starting the later event while the earlier coordinate is fractional would violate (2). This gives (3) and the cube construction. ∎

There are three distinct meanings:

| Drawn position or motion | Interpretation |
|---|---|
| A vertex $\mathbf1_I$ | Exactly the native subset $I$ |
| A fractional point $x$ | Auxiliary progress parameters for the antichain $A_x$, after $I_x$; all subsets in (3) are native |
| A curve outside $K(P)$, or an unverified history-dependent continuation | Geometrically drawable, but not authorized by this interpretation |

Fractional progress is an added reading aid. The native law supplies its justification: all its serializations are executable. It does not assert that the original subject has continuous native states.

### 2.2 Exact distances and constructive witnesses

**Theorem 2.** For native states $I,J$,

\[
d(I,J)=|I\triangle J|.
\tag{4}
\]

A shortest witness removes $I\setminus J$ in reverse topological order and then adds $J\setminus I$ in topological order.

**Proof.** Every differing event must be changed at least once. When removing an event $p\in I\setminus J$, any retained successor would either belong to $J$, forcing $p\in J$, or belong to $I\setminus J$ and have been removed earlier. Thus removal is legal. When adding $q\in J\setminus I$, each prerequisite belongs to $J$ and is either retained or has already been added. Each differing event is changed once. ∎

The same equality holds for fractional endpoints in the intrinsic $\ell_1$ path metric:

\[
d_{K(P)}(x,y)=\sum_{p\in P}|x_p-y_p|.
\tag{5}
\]

For the upper bound, decrease coordinates from $x$ to $z=\min(x,y)$ in reverse topological order; then increase them from $z$ to $y$ in topological order. If decreasing a prerequisite makes it less than one, all successors that need to become zero have already done so. If increasing an event makes it positive, every prerequisite has already reached its required value one. The path stays in $K(P)$, and its length is the right side of (5). Coordinate variation gives the reverse inequality.

This explains the choice of path metric. On an independent two-event square, an unrestricted Euclidean diagonal would have length $\sqrt2$, whereas the native minimum is two. Manhattan length preserves the promised cost.

### 2.3 Native intermediate states and shortest-route exclusions

For a native waypoint $W$, direct coordinate counting gives

\[
\begin{aligned}
d(I,W)+d(W,J)-d(I,J)
={}&2|(I\cap J)\setminus W|\\
&+2|W\setminus(I\cup J)|.
\end{aligned}
\tag{6}
\]

Consequently,

\[
\boxed{W\text{ lies on some shortest route }I\to J
\iff I\cap J\subseteq W\subseteq I\cup J.}
\tag{7}
\]

If (7) holds, concatenate the witnesses from Theorem 2 for $I\to W$ and $W\to J$. If it fails, one event certifies failure: it is present at both endpoints but omitted at $W$, or absent at both endpoints but included at $W$. Equation (6) gives the exact extra cost imposed by $W$.

To request a native intermediate at distance $k$, take state $k$ of the constructed shortest witness, for $0\le k\le|I\triangle J|$. A native midpoint exists at equal integer distances exactly when this length is even; for odd length the two middle native states differ by one move. An auxiliary metric midpoint is not a substitute for this operation.

A topological ordering gives an unrestricted distance/waypoint/witness algorithm with $O(n+m)$ preparation and $O(n)$ query work. The shipped source compiler additionally computes transitive closure; requesting minimum chain coordinates also invokes matching, with the larger preparation bound in §3. Listing every full $n$-bit state of an $n$-move witness can itself require $\Theta(n^2)$ output bits; an initial state plus the changed-event list avoids that repeated output. No enumeration of all ideals is needed for these direct queries.

## 3. Derive a readable placement

### 3.1 Chain coordinates

Compute a partition $P=C_1\sqcup\cdots\sqcup C_k$ into chains, with

\[
C_h=(c_{h,1}<\cdots<c_{h,r_h}).
\]

Define the placement coordinates

\[
u_h(x)=\sum_{s=1}^{r_h}x_{c_{h,s}}.
\tag{8}
\]

Along a chain, (2) forces a prefix of ones, at most one fractional coordinate, then zeros. Hence (8) has the explicit inverse

\[
x_{c_{h,s}}=\min(1,\max(0,u_h-s+1)).
\tag{9}
\]

It therefore identifies no distinct states or fractional points. For any $x,y\in K(P)$, the two vectors restricted to a chain are coordinatewise ordered, so

\[
\sum_s|x_{c_{h,s}}-y_{c_{h,s}}|
=|u_h(x)-u_h(y)|.
\tag{10}
\]

Summing proves an exact $\ell_1$ isometry into $\mathbb R^k$. At a native vertex, $u_h$ is the length of the completed prefix of chain $C_h$. Thus selecting integer coordinates decodes directly to a native candidate subset; the cross-chain prerequisite check decides whether it is valid.

The chain partition is derived, not supplied as a geometric axis choice. Form a bipartite graph with left and right copies of $P$, joining $p_L$ to $q_R$ when $p<q$. A maximum matching of size $M$ gives disjoint directed chains and therefore $n-M$ chains. Conversely, a partition into $k$ chains gives $n-k$ matched successive pairs. This proves optimality among chain partitions. Transitive closure and a basic augmenting-path implementation take polynomial time, for example $O(n(n+m)+n^3)$. Dilworth's theorem identifies this minimum with the largest antichain size [D, Theorem 1.1].

A source can have several minimum partitions. All give valid charts; no unique axis orientation is claimed.

### 3.2 The complete planar region for two chains

Suppose $k\le2$, and write the chains as $a_1<\cdots<a_r$ and $b_1<\cdots<b_s$; a chain may be empty. An integer pair $(i,j)$ denotes exactly

\[
\{a_1,\ldots,a_i\}\cup\{b_1,\ldots,b_j\}.
\]

Let

\[
L(i)=\max\bigl(\{0\}\cup\{t:b_t<a_v\text{ for some }v\le i\}\bigr),
\]

and let $U(i)$ be the largest $j$ for which every $a$-prerequisite of $b_1,\ldots,b_j$ has rank at most $i$. Then

\[
(i,j)\text{ is native}\iff L(i)\le j\le U(i).
\tag{11}
\]

The whole continuous image of $K(P)$ is

\[
\begin{aligned}
&\bigcup_{i=0}^{r}\bigl(\{i\}\times[L(i),U(i)]\bigr)\\
{}\cup{}&\bigcup_{i=0}^{r-1}\bigl([i,i+1]\times[L(i+1),U(i)]\bigr).
\end{aligned}
\tag{12}
\]

At a fractional $a$-coordinate between $i$ and $i+1$, all prerequisites of $a_{i+1}$ must already be complete, giving the lower bound $L(i+1)$. No positive progress of a $b$-event may require $a_{i+1}$, giving the upper bound $U(i)$. At integer $i$, (11) gives the vertical section. This proves (12). Acyclicity implies $L(i+1)\le U(i)$: prerequisites of $a_{i+1}$ cannot themselves require $a_{i+1}$ or a later $a$-event.

These boundary arrays and rectangles describe the region without a table of its vertices. A full explicit drawing can still have $(r+1)(s+1)$ native dots. The distinction between compact derivation and display area matters.

### 3.3 A structural reason to use more than a tree

**Proposition 3.** The native metric of the unrestricted prerequisite system embeds isometrically in a weighted tree **if and only if $P$ is a chain**.

For a chain, the ideals are prefixes and the native transition graph is a path. Otherwise choose incomparable $a,b$, and let $I$ be the union of their strict predecessor sets. The four native states

\[
I,\ I\cup\{a\},\ I\cup\{b\},\ I\cup\{a,b\}
\]

have opposite-pair distance sums $2,2,4$, violating the tree four-point condition. The condition's sufficiency for a general finite metric is Buneman's theorem [B, Theorem 2].

The largest cube in $K(P)$ has dimension equal to the largest antichain size. Lemma 1 gives the upper bound. For an antichain $A$, take the union $I$ of its strict predecessor sets; all $I\cup S$, $S\subseteq A$, form an $|A|$-cube. This dimension describes independent progress coordinates. It is **not** a lower bound on every adequate depiction: the full transition graph is a one-dimensional geometric graph with different costs of display and reading.

## 4. How a drawn path becomes a native witness

The interactive reader selects native vertices, not arbitrary screen positions, as endpoints. It displays a route as a sequence of unit grid edges. Following an enabled edge changes the labelled event; the next full native subset is shown. A native midpoint is selected from this sequence.

The continuous extension also has an exact decoder. Take a finite piecewise-affine path with rational breakpoints and native endpoints. For each segment from $x$ to $y$, check the source-derived condition

\[
\forall(p\to q),\quad
(x_q=y_q=0)\ \lor\ (x_p=y_p=1).
\tag{13}
\]

**Lemma 4.** Given valid endpoints, (13) is equivalent to the whole straight segment lying in $K(P)$.

**Proof.** The implication from (13) follows by affine interpolation. Conversely, if neither alternative holds for some edge, the segment midpoint has positive $q$-coordinate and $p$-coordinate less than one. It violates (2). ∎

Endpoints alone do not suffice: for the chain $p<q$, $(0,0)$ and $(1,1)$ are valid, but their straight diagonal is invalid.

For a certified path, threshold coordinates at $1/2$. Every resulting subset is an ideal, because a coordinate at least $1/2$ forces all its prerequisites to equal one. Split each segment at its finitely many threshold-crossing times. At simultaneous changes, the changing coordinates are fractional and therefore incomparable; serialize their changes. For a threshold touch or plateau, include the breakpoint values and sample the intervening open intervals, remove consecutive duplicate states, and serialize the remaining changes. This yields a finite legal native route. `Source.decode_path` implements these operations using exact fractions.

An $\ell_1$ geodesic between native endpoints is coordinatewise monotone: any reversal would increase total variation beyond (5). Its decoded route therefore has exactly $|I\triangle J|$ moves. **An arbitrary oscillating curve need not preserve length under decoding.** A short oscillation around a threshold can generate an addition and a removal. The promise is legality for certified finite paths, and optimality for geodesics. For $M$ affine segments each coordinate crosses or reaches a fixed threshold at most once per nonconstant segment, giving at most $nM$ serialized toggles; breakpoint touches can use the two adjoining segments. Rational comparisons and sorting require polynomial work in $M,n$ and the rational input bit lengths. Printing every full state can require $O(n^2M)$ bits.

The decoder is a history-free operation. With a history law, use the directed lift below; a geometric interpolation does not license resetting or discarding memory.

## 5. Derive the necessary history distinctions

### 5.1 Exact criterion and minimum

Let $V$ be the native state set and let $\mathcal L\subseteq V^+$ be any prefix-closed legal-history language with all singleton starts legal. For a legal history $h$, define its future residual

\[
R(h)=\{w\in V^*:hw\in\mathcal L\}.
\]

Appending $w$ does not duplicate the endpoint or reset the history. Define

\[
h\sim k\iff
\operatorname{last}(h)=\operatorname{last}(k)
\quad\text{and}\quad R(h)=R(k).
\tag{14}
\]

**Theorem 5.** The directed graph with vertices $[h]$, projection
$\pi([h])=\operatorname{last}(h)$, and edges

\[
[h]\xrightarrow{v}[hv]\qquad(hv\in\mathcal L)
\tag{15}
\]

gives an exact deterministic lift of every native history from its singleton starting class. It has the minimum number of distinguishable history positions among deterministic systems that preserve the native endpoint and answer all future-continuation queries.

**Proof.** Equal residuals imply that $hv$ is legal exactly when $kv$ is legal, and

\[
R(hv)=\{w:vw\in R(h)\}=R(kv).
\]

Thus (15) is well defined. Induction proves unique lifting and exact legality. Any deterministic history summary that identifies $h,k$ must make identical decisions on every continuation, so it can identify them only when their residuals agree. Requiring native endpoint preservation gives (14). The constructed graph attains that bound. ∎

This is the endpoint-preserving version of the residual construction for finite automata [RS, §2]. Its proof is given here because the endpoint requirement is consequential.

**Corollary.** A single position per native state with freely composable local route segments is exact exactly when

\[
\operatorname{last}(h)=\operatorname{last}(k)
\Longrightarrow R(h)=R(k).
\tag{16}
\]

If a native state has $r_v$ residual classes, the reading must retain at least $r_v$ distinguishable contexts there, or $\lceil\log_2r_v\rceil$ bits if encoded as bits. Separate positions, a visible context indicator, or explicit context-sensitive rules can supply these distinctions. This lower bound concerns deterministic readings of all continuations, not every possible restricted query interface.

### 5.2 Effective construction from finite forbidden words

For the supplied finite $F$, keep the longest suffix of the executed history that is a proper prefix of a word in $F$. On appending a state, reject if a forbidden word has become a suffix; otherwise retain the new longest proper-prefix suffix. The invariant follows by induction: a newly completed forbidden word must end at the new symbol, and its earlier symbols were a suffix that was a proper forbidden-word prefix.

If $L_F=\sum_{f\in F}|f|$, the number of monitor states is at most

\[
q\le1+\sum_{f\in F}(|f|-1)\le1+L_F.
\tag{17}
\]

Generate only source-valid single-event moves, update the monitor, and reject forbidden transitions. This produces at most $Nq$ endpoint–monitor pairs, where $N$ is the number of ideals. A dense transition table over all $2^n$ possible bitstrings is unnecessary. The monitor itself need not be minimal; partition refinement of the product reachable from **all singleton native starts**, beginning with native-endpoint classes, yields the global quotient (14). A single-query search may prune positions unreachable from that query's starting context.

For a waypoint query add a Boolean recording whether the continuation has visited $W$, including its initial state. Breadth-first search then returns a shortest legal witness in at most $2Nq$ derived positions. The monitor is carried through the waypoint unchanged.

Equivalently, if the starting lifted position is $s$ and $F_v=\pi^{-1}(v)$,

\[
D(s,J)=d(s,F_J),\qquad
D_{\mathrm{via}\ W}(s,J)
=\min_{z\in F_W}\bigl(d(s,z)+d(z,F_J)\bigr).
\tag{18}
\]

The **same $z$** joins the segments. A globally shortest route through $W$ exists exactly when both optima are finite and equal. Summing two independently restarted native distances is unsound.

### 5.3 Certificates a reader can check

A route certificate lists the native states and the monitor after each step. The checker recomputes every event toggle, prerequisite check, and monitor update directly from the source.

An unreachability certificate gives a finite set $S$ of lifted positions such that:

1. The starting position belongs to $S$.
2. Every source-enabled successor of every position in $S$ belongs to $S$.
3. No accepting target belongs to $S$.

Induction proves that every reachable position lies in $S$. For a shortest-distance certificate also assign nonnegative integer labels $\ell$, set the starting label to zero, give every other position an enabled predecessor with label one less, and require

\[
u\to v\Longrightarrow\ell(v)\le\ell(u)+1.
\]

Predecessors give routes of the assigned lengths; edge inequalities exclude shorter routes. The certificate verifier does not run BFS. All included successors must be recomputed from the native source, so omitting an inconvenient edge invalidates the certificate. Verification is relative to the source and query it checks: `--against` binds the certificate to an independently supplied source file, and supplied `--start`, `--goal`, and `--via` bind it to the intended fresh-start query. Without those options, it verifies the source and query recorded in the certificate.

### 5.4 Exactly when a history-dependent square may be filled

A native square alone no longer justifies interchangeable tracing. At a lifted start $q_\varnothing$, a proposed directed monotone cube needs one residual class $q_S$ for **every subset** $S$ of its oriented moves, such that all orders of $S$ are legal and end at $q_S$. Equivalently, all required directed edges exist and all directed square faces commute. Adjacent transpositions then relate every pair of orderings.

Agreement only after the complete set of moves is insufficient: intermediate contexts can differ and merge later. For unrestricted reverse tracing, the proposed reverse edges must additionally return the stipulated preceding classes. Native reversibility does not make memory updates invertible.

The delivered implementation therefore uses checked directed edges with visible memory for history-filtered sources. Its pale base squares are placement and measurement aids, not authorization to skip states or identify contexts.

## 6. The two separating tests

### 6.1 Star, cycle, and the filled Manhattan square

![Tree, boundary, and metric completion](figures/01_metric_diagnostics.png)

For a four-leaf star with unit branches, every distinct terminal distance is two; the three opposite-pair sums are $4,4,4$. For a unit four-cycle they are $2,2,4$.

In the minimal subtree spanning any four terminals, let $t\ge0$ be the length of its central connecting path, allowing $t=0$. The three sums consist of the total pendant contribution once, and that contribution plus $2t$ twice. Hence the two largest sums agree. The cycle fails this necessary condition, so no weighted tree preserves its terminal distances.

Place the cyclic terminals at the four corners of a unit square. Its boundary path metric and the filled square's Manhattan metric both give adjacent distance one and opposite distance two. They make different path promises:

| Native use | Boundary drawing | Filled-square drawing |
|---|---|---|
| Terminal distances only | Exact | Exact |
| Continuous paths in the native cycle | Boundary curves are native | A center-crossing diagonal is not a curve in the native cycle |
| Four bit states with independent toggles | Edges give native moves | A diagonal may encode either two-toggle serialization, under the explicit decoder |
| A native state at the center | No such terminal state | No such bit state; the center is auxiliary |

An isometric drawing does not decide which row is promised. If only the terminals are native states, an unlabelled tree branch point is likewise an auxiliary routing junction unless a native operation supplies an additional denotation.

The distinction persists for the canonical tight span. For a finite metric $X$, define

\[
\Delta(X)=\{f\in\mathbb R^X:f(v)+f(w)\ge d(v,w)\};
\]

its pointwise-minimal functions form the injective hull $E(X)$ under the supremum metric. The map $v\mapsto d(v,-)$ is isometric, and the hull is geodesic and unique up to isometry fixing $X$ [L, §§2–3, Theorem 3.3]. These metric properties do not assign native states or native histories to its added positions.

For the four-cycle, label vertices cyclically $0,1,2,3$. The diagonal inequalities give $f_i\ge0$. An extremal function satisfies $f_0+f_2=f_1+f_3=2$. Indeed, if an opposite sum exceeded two, one of its coordinates would exceed one, and every constraint involving that coordinate would be strict; it could be decreased, contradicting minimality. Conversely, opposite equalities prevent any coordinate decrease. Thus write

\[
f=(s,t,2-s,2-t),\qquad |s-t|\le1,\quad1\le s+t\le3.
\]

Under

\[
u=(s+t-1)/2,\qquad v=(s-t+1)/2,
\]

this is exactly $0\le u,v\le1$, and

\[
\|f-f'\|_\infty
=\max(|\Delta u+\Delta v|,|\Delta u-\Delta v|)
=|\Delta u|+|\Delta v|.
\]

So the tight span itself is the **filled Manhattan square**. Its center has distance one from every terminal. None of the four native terminals has that distance profile. A total decoder preserving all those distances therefore cannot map the center to a native terminal. It can still interpret the center as an auxiliary measuring point.

### 6.2 Identical distances, different shortest passages

Use native states $00,01,10,11$, with one-bit moves. Compare the unrestricted language with the language forbidding

\[
(00,01,11),\qquad(11,01,00).
\tag{19}
\]

Every pairwise fresh-start shortest distance stays equal to Hamming distance. Every adjacent transition is legal; the only removed length-two corner passages have alternatives through `10`.

The minimal deterministic endpoint-preserving lift is:

| Lifted position | Native projection | Enabled successors |
|---|---|---|
| $A$ | 00 | $B_A,C$ |
| $C$ | 10 | $A,D$ |
| $D$ | 11 | $B_D,C$ |
| $B_0$ | 01, fresh start | $A,D$ |
| $B_A$ | 01, arrived from 00 | $A$ |
| $B_D$ | 01, arrived from 11 | $D$ |

The three positions over 01 have immediate native continuations $\{00,11\}$, $\{00\}$, and $\{11\}$. They must be distinct. Histories ending at each of 00, 10, and 11 need no further distinctions. This proves the six-position minimum, rather than merely exhibiting a sufficient expansion.

![The six-position directed history lift](figures/03_history_lift.png)

Both subjects have $d(00,11)=2$. Only the unrestricted subject has a globally shortest route $00,01,11$. In the restricted subject,

\[
D_{\mathrm{via}\ 01}(00,11)=4,
\]

with witness

\[
00,01,00,10,11.
\]

Length two is forbidden, and the underlying four-cycle is bipartite, so every route from 00 to 11 has even length. This proves optimality of the four-move witness. The restriction denies a **shortest passage through 01**, not every route through 01.

Independent legal segments $00,01$ and $01,11$ terminate and start at $B_A$ and $B_0$, respectively. They cannot be concatenated at one lifted position. This is the exact information the drawing or its rules must expose.

### 6.3 Harmless renaming

A bijection $\sigma:V\to V'$ transports the native law and gives

\[
R(\sigma h)=\sigma R(h),\qquad[h]\longmapsto[\sigma h].
\]

This is an isomorphism of the directed lifts preserving native projection. Event renaming likewise permutes the coordinates of $K(P)$. A selected chain partition and tie-breaking order can be transported with it. Re-running a lexical tie-break after renaming need not pick the same witness; the accepted answer and the set of valid witnesses are invariant. In a symmetric square there is no reason to privilege one of the two symmetric shortest routes.

## 7. A changed source and an unfamiliar query

The first nontrivial source uses six events and six prerequisite edges:

\[
a_1<a_2<a_3,\quad b_1<b_2<b_3,\quad b_1<a_2<b_3.
\]

Its derived boundaries are

\[
L=(0,0,1,1),\qquad U=(2,2,3,3).
\]

Adding the single native prerequisite $b_2<a_2$ changes the lower boundary to $L=(0,0,2,2)$. No placement or route table is supplied for either input.

![A prerequisite change alters the derived region and witness](figures/02_prerequisite_change.png)

| Computed quantity | Original source | Add $b_2<a_2$ |
|---|---:|---:|
| Native positions | 12 | 10 |
| Undirected native transitions | 16 | 12 |
| Independent unit squares | 5 | 3 |
| Shortest empty-to-full histories | 12 | 6 |
| Shortest empty-to-full length | 6 | 6 |

The original witness adds $a_1,b_1,a_2,a_3,b_2,b_3$. The changed source rejects it when $a_2$ is added before $b_2$; the new witness adds $a_1,b_1,b_2,a_2,a_3,b_3$. In particular the former native position $(2,1)$ is removed. Its rejection certificate is “$a_2$ present; prerequisite $b_2$ absent.”

For a query not needed to build the drawing, choose in the original chart

\[
I=(1,2),\quad J=(3,1),\quad W=(2,2).
\]

The selected native subsets are $\{a_1,b_1,b_2\}$, $\{a_1,a_2,a_3,b_1\}$, and $\{a_1,a_2,b_1,b_2\}$. Their distance is three, and a shortest witness through $W$ is

\[
(1,2),(2,2),(3,2),(3,1).
\]

Selecting $W'=(0,1)$ instead makes the shortest-through length five. Event $a_1$, present at both endpoints and absent at $W'$, certifies the excess of two moves.

In the explorer, load the original prerequisite preset, choose start/goal/waypoint modes, and click these integer dots. Equivalently enter the bitstrings `100110`, `111100`, and `110110`; use `000100` for the rejected shortest waypoint. The implementation derives the answer from the current source, so edited prerequisites and new selections do not rely on a stored catalogue of examples.

For a true absence example, use two independent events and forbid the two words `01,11` and `10,11`. From 00, state 11 is unreachable. The generated closed reachable set has native projections 00, 01 and 10 and excludes both possible final transitions into 11.

## 8. Comparison with the required baselines

| Construction on the same native use | What it establishes | What must additionally be supplied or paid for |
|---|---|---|
| Draw every native transition | Exact routes for a history-free finite graph | Can require exponentially many vertices and edges; history needs state expansion |
| Draw the endpoint–monitor product | Exact finite-history routes and absence; the same semantics as our checked history edges | Up to $Nq$ positions; minimizing requires analysis of residuals; no asymptotic search advantage is claimed for our history mode |
| Display the native distance matrix | Pair distances; for history-free unit moves, recover every edge by testing distance one and then search for a witness | $\Theta(N^2)$ entries; no contextual continuation rule; the two laws in (19) have the same matrix |
| Reconstruct an additive tree metric | Exact distances and unlabelled routing branch points under the four-point condition | A branch point need not be a native state; a path interpretation remains necessary; independent toggles obstruct a tree |
| Injective hull or another isometric geodesic extension | Exact named-point distances, with added metric paths | Added points and curves need a native decoder; the four-cycle hull already supplies the misleading center passage if misread |
| The derived $K(P)$ chart | Exact costs, native vertices, independently serializable fractional progress, direct shortest witnesses | Finite-resolution display cost; unrestricted width cannot be shown by one faithful two-axis chart |

### An adequate competing interpretation

Consider the convex order polytope

\[
O(P)=\{x\in[0,1]^P:p<q\Longrightarrow x_p\ge x_q\}.
\]

It permits fractional positions excluded by $K(P)$. For the chain $p<q$, its diagonal $(t,t)$ is permitted as a metric curve. It cannot mean “$q$ is partially executed while its prerequisite $p$ is unfinished” under the independent-progress reading of §2.

It can nevertheless solve the same **native shortest-witness** task with a different decoder. The line from $\mathbf1_I$ to $\mathbf1_J$ stays in $O(P)$, is an $\ell_1$ geodesic, and changes exactly the coordinates in $I\triangle J$. At simultaneous threshold changes, remove the decreasing coordinates in reverse topological order and add the increasing coordinates in topological order. The proof of Theorem 2 gives a legal shortest serialization. For the chain diagonal this returns $\varnothing,\{p\},\{p,q\}$.

Thus the discrete task does not force one continuous completion. $K(P)$ has the stronger local guarantee that fractional coordinates are independent and can be serialized in every order. The order polytope needs dependency-sensitive serialization. A designer can choose between these promises explicitly.

### Relation to the linked project work

[Q150](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q150.md) derives graduations under a supplied positive-threshold reading, including work from full metric and lattice tables. The present construction starts from a compact prerequisite law, derives executable path semantics and auxiliary-point meanings, and supplies the history obstruction. Chain partition alone would not close this request. [Q101](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q101.md) concerns exact synthesis within specified grammars; [Q86](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q86.md) concerns Euclidean metric and rigidity questions. Neither type of placement guarantee by itself interprets a new intermediate state or a concatenated history.

## 9. Construction, inspection, and precision costs

### 9.1 The input is substantially smaller than its answers

For two independent chains of length $r$, the source has $2r$ events and $2r-2$ prerequisite edges. It specifies $(r+1)^2$ native states, $2r(r+1)$ transitions, and $\binom{2r}{r}$ shortest empty-to-full histories.

| $r$ | Events | Native states | Transition edges | Shortest histories |
|---:|---:|---:|---:|---:|
| 4 | 8 | 25 | 40 | 70 |
| 8 | 16 | 81 | 144 | 12,870 |
| 16 | 32 | 289 | 544 | 601,080,390 |
| 32 | 64 | 1,089 | 2,112 | 1,832,624,140,942,590,534 |

The boundary description (12) uses $O(r)$ integers. A distance and one shortest witness use endpoint coordinates and the DAG, not the set of all schedules.

For an antichain of $n$ events, the same construction describes a single $n$-cube with $2^n$ native vertices, $n2^{n-1}$ edges, $3^n$ faces of all dimensions including vertices, and $n!$ shortest empty-to-full histories. This gives an exponential separation between the compact source and full transition enumeration. The theorem does not claim an exponential number of dots can be read on a fixed screen.

### 9.2 History costs

For a partition into $k$ chains, each ideal has at most $2k$ neighbors: at most one addition and one removal per chain. A waypoint product has at most $2Nq$ positions and $4kNq$ outgoing edges before the filter rejects some. Explicit search and its full closure certificate are polynomial in these derived sizes. For $k\le2$, $N\le(r+1)(s+1)=O(n^2)$, so finite forbidden-word reachability is polynomial in $n$ and the supplied pattern length. For unbounded width, $N$ can be exponential.

The implementation stores bitstrings and proper-prefix words and computes suffix matches on demand. Its naive suffix comparison is polynomial in $L_F$; it does not charge an unbounded bitstring operation as constant time. Writing each certificate record also costs at least the bits needed for its native state and memory. The code is intended as an exact reproducible implementation, not an optimized automata library.

This comparison credits the ordinary symbolic baseline: product-graph BFS is the correct standard method for finite history. Geometry adds a native placement, interpretable intermediates, and visible context. It does not remove the necessary memory or guarantee a faster arbitrary history search.

### 9.3 An actual display

The interactive file uses a fixed pitch of 64 CSS pixels per native grid step, with at least 16-pixel-radius hit regions. Large diagrams scroll; they are not uniformly shrunk until dots become indistinguishable. It supports up to 40 events and 2,000 rendered native positions, and it explicitly reports when the two-chain chart or its implementation budget is exceeded. Such a report is **not** an unreachability answer.

For a pointing uncertainty of at most 8 CSS pixels in each coordinate, neighboring integer positions remain unambiguous at this pitch. More generally, nearest-grid selection is unique when the coordinate error is strictly less than half the pitch. Exact state selection comes from the selected integer coordinates, not from numerical inference of subpixel distances. Event labels and printed integer move counts verify the reading.

A complete independent $r$-by-$s$ grid spans $64r$ by $64s$ pixels before margins. At $r=s=32$, that is 2,048 by 2,048 pixels; this 64-event scaling calculation is beyond the demo's 40-event limit. Panning, a query-specific view, or multiple sheets are necessary on a smaller display. Higher-width charts require an atlas or another interface; this deliverable does not claim a faithful planar projection of every high-dimensional source.

All computations for native positions and distances use integers. The separate continuous decoder uses rational coordinates and comparisons, so it requires no estimate of equality from a raster image. If an arbitrary fractional point is used, its rational coordinate data must accompany it. A displayed dot alone cannot provide arbitrarily precise real data.

Tracing a witness of $\ell$ moves requires $\ell$ transition inspections, plus reading the needed labels. A negative certificate may require checking the entire reached set. The interactive implementation computes and exports those checks; no constant-time visual recognition of arbitrary absence is promised.

## 10. Detecting and repairing a misleading drawing

| Misleading claim | Exact detection | Repair preserving the promised task |
|---|---|---|
| An integer position is a native state | Find a present event with a missing prerequisite | Remove or mark the position; recompute the chart after source changes |
| A straight segment stays in the independent-progress region | Test (13); a failed edge is violated at its midpoint | Use the coordinate-order path of Theorem 2, or explicitly change the decoder |
| A fractional midpoint names a native midpoint | Compare its fractional status and the requested integer distance | Mark it auxiliary; return the appropriate step of a native shortest route |
| Two legal segments concatenate at the same native state | Compare their residual classes, or execute the monitor continuously | Separate the history positions or show persistent context |
| A history-dependent square permits arbitrary order | Check every subset class and its directed face diamonds | Remove the fill, split contexts, or supply a checked explicit order |
| No route exists | Verify source-derived successor closure and target exclusion | If closure fails, restore the omitted successor and rerun the search |
| A route is globally shortest through a waypoint | Compare the two optima in (18) | Report the longer through-waypoint optimum and its witness |

No repair silently promotes an auxiliary position to a native subset or silently resets a history.

## 11. Limits when the hypotheses are removed

**Finite native states do not imply finite memory.** Use three native states $s,p,m$ with excursions $s,p,s$ and $s,m,s$. The first increments a counter; the second decrements it and is permitted only when the counter is positive. Start at $s$ with counter zero. Histories of $j$ increments all end at the same native state $s$. If $j>k$, the suffix of $k+1$ decrements is legal after the first and illegal after the history of $k$ increments. There are infinitely many residual classes over $s$. The same distinguishable-continuation argument therefore excludes every finite deterministic lift preserving all continuation answers. An unbounded counter annotation is possible, with unbounded information and inspection cost.

**Fresh-start shortest values need not even form a metric.** On the five-cycle $a-b-c-d-e-a$, forbid $a,b,c$ and its reverse. Then $d(a,b)=d(b,c)=1$, but $d(a,c)=3$, since the two-edge route is forbidden and $a,e,d,c$ is allowed. Triangle inequality fails. Metric constructions cannot be applied merely because a table of pairwise minima was computed. The four-state diagnostic deliberately avoids this simpler failure.

The principal positive theorem therefore claims finite construction for the stated finite-monitor class, exact native shortest arithmetic for the unrestricted prerequisite class, and the residual obstruction for more general histories. It makes no claim to infer one universally correct geometry from an arbitrary mathematical description, to solve every infinite-history reachability problem, or to establish a universal perceptual optimum.

## 12. Reproducible evidence

Run from the extracted directory with Python 3.10 or later:

```bash
python3 reproduce.py
```

The exact solver and audits use only the standard library. Rebuilding the already supplied SVG/PNG figures additionally uses Matplotlib; `python3 make_figures.py` performs that optional rendering step. The standalone explorer requires a browser with JavaScript and no network access.

Direct witness and certificate commands are:

```bash
python3 q169_core.py inputs/taboo.json --start 00 --goal 11 --via 01 --out taboo-check.json
python3 q169_core.py taboo-check.json --verify --against inputs/taboo.json --start 00 --goal 11 --via 01
python3 q169_core.py inputs/blocked.json --start 00 --goal 11 --out blocked-check.json
python3 q169_core.py blocked-check.json --verify --against inputs/blocked.json --start 00 --goal 11
```

The first answer is four with a native witness; the second query answer is `null`, with a closed reached-set certificate. Neither verifier trusts a stored route answer.

The independent geometry audit enumerates all forward DAGs on one through five events, deduplicates their transitive closures, and compares the claims to explicit native-state BFS. Every finite poset of these sizes admits a topological numbering, so this covers them up to renaming, with some isomorphic orders appearing more than once. Fractional checks use coordinates in $\{0,1/4,1/2,3/4,1\}$ through four events.

| Independent audit | Checked |
|---|---:|
| Distinct naturally labelled posets, $n\le5$ | 407 |
| Native pair distances and constructed routes | 73,786 |
| Endpoint–waypoint triples | 1,135,450 |
| Fractional endpoint pairs and coordinate geodesics | 998,210 |
| Two-chain fractional isometry pairs | 86,728 |
| Explicit tree-obstruction quartets | 402 |
| Four-cycle histories through 12 moves | 32,764 |
| Fresh-start history pair distances | 16 |
| History waypoint queries | 64 |
| Renamings of the four native states | 24 |

The history audit compares direct forbidden-substring scanning, a suffix monitor, and the six-position lift. All 32,764 histories agree: 8,012 accepted and 24,752 rejected. It checks all 24 renamings and 1,920 renamed distance queries. `implementation_audit.py` separately tests the shipped compiler and rejects forged certificates; its exact counts are recorded in `implementation_audit_results.json`. The browser's actual JavaScript is tested with Node: six generated certificates verify independently in Python. A further 13 checks execute the full script's registered UI handlers with a small DOM shim, including native-dot clicks, retained context, rejected continuations, stale-result invalidation, and downloads; both downloaded certificates verify in Python. The resulting chart SVGs were extracted for inspection. This is not a browser layout test: the environment had no usable headless browser binary.

The proofs establish the unbounded results. These finite enumerations test the implementations, the examples, and the stated edge cases; they are not substituted for the proofs.

## 13. Disposition of the request

| Requested obligation | Resolution |
|---|---|
| Start from native states and laws | Prerequisite DAG, ideal states, single-event changes, optional forbidden words (§1) |
| Derive placements and meanings of the intervening space | Native commutation cubes, exact auxiliary semantics, derived chain charts (§§2–3) |
| Return native witnesses or justify absence on new queries | Constructive routes, waypoint certificates, product search and closed reached sets (§§4–5, 7) |
| Distinguish metric preservation from admissible passage | Star/cycle/tight-span calculation and typed point meanings (§6.1) |
| Handle the history diagnostic without invalid gluing | Minimal six-position lift and exact shortest-through value four (§6.2) |
| Transport harmless renaming | Isomorphism of residual lifts and coordinate permutation (§6.3) |
| Compare competing methods and geometries | Transition/state expansion, distance matrix, tree, tight span, order polytope (§8) |
| Give a structural reason or tradeoff | Tree iff chain, cube dimension, minimum history distinctions, source/display costs (§§3, 5, 9) |
| Figures, changed inputs, executable checks, precision | Three figures, editable offline drawing, changed prerequisite, exact code and audits (§§7, 9, 12) |
| Report the limits | Explicit display budgets, high-width growth, finite-memory obstruction, nonmetric history minima (§§9, 11) |

No proof obligation in this declared result is left as a conjecture or an implementation placeholder.

## References

- **[B]** Peter Buneman, “A Note on the Metric Properties of Trees,” *Journal of Combinatorial Theory, Series B* 17 (1974), 48–50. [Original paper](https://homepages.inf.ed.ac.uk/opb/homepagefiles/phylogeny-scans/metricproperties.pdf). Four-point characterization and tree realization.
- **[L]** Urs Lang, “Injective hulls of certain discrete metric spaces and groups,” *Journal of Topology and Analysis* 5 (2013), 297–331. [Full preprint](https://arxiv.org/pdf/1107.5971). §§2–3 give the injective-hull construction and its universal metric properties, following Isbell.
- **[AOS]** Federico Ardila, Megan Owen and Seth Sullivant, “Geodesics in CAT(0) cubical complexes,” *Advances in Applied Mathematics* 48 (2012), 142–163. [Original paper](https://fardila.com/Articles/cat0.pdf). Posets with inconsistent pairs and order-ideal cube complexes.
- **[D]** R. P. Dilworth, “A Decomposition Theorem for Partially Ordered Sets,” *Annals of Mathematics* 51 (1950), 161–166. [Original paper](https://mathweb.ucsd.edu/~asuk/dilworth.pdf). Chain partition and antichain theorem.
- **[RS]** Michael O. Rabin and Dana Scott, “Finite Automata and Their Decision Problems,” *IBM Journal of Research and Development* 3 (1959), 114–125. [Original paper](https://www.cs.cmu.edu/~lblum/flac/Handouts_pdf/rs.pdf). §2 gives the residual finite-index criterion.
