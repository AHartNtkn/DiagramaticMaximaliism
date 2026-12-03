# Q125 resolved: deriving selectable geometry from permitted changes

## 1. Result and scope

There is a constructive answer for an unbounded family: **finite distributive state lattices with specified legal cover edits**. The construction derives elementary semantic distinctions from the state order, lays them out as cells, and makes the boundary of each occupied prefix selectable. The input supplies neither those cells nor the prefix coordinates. An exact optimization chooses the layout and the actions it groups into a gesture.

The essential restriction is geometric: one gesture moves one already selected prefix boundary; crossing a cell boundary changes exactly that cell's membership. It cannot invoke an unrelated update. Within this device class, a maximum-weight matching gives an optimal drawing for an explicit combination of the number of selectable boundaries and the number of gestures in a workload. The construction preserves state equality, the state order, and every supplied edit invariant. Its transition relation is exactly the original permitted relation.

The continuous selection question has a different answer. A selectable witness can be locally well defined while its identity cannot be recovered from the final mathematical state. The quadratic in the request gives such an obstruction. Sections 7–9 distinguish unique path lifting, endpoint reconstruction, explicit reselection, and branching at a collision.

This resolves the request for the effective family chosen here. It does not claim a universal optimizer over every effective mathematical theory or every possible display device. All optimality and impossibility statements below name their device and path assumptions.

**Deliverables.** `lattice_synth.py` is the complete generic synthesizer and SVG renderer. `heldout_check.py` independently checks a fresh arithmetic specification. `root_check.py` checks the polynomial controls using exact rational arithmetic. The input JSON files, generated certificates, drawings, and reports accompany this document in `Q125-replay.zip`.

## 2. Semantic input and the reusable device

### 2.1 Input

An input consists of:

1. A nonempty finite set of legal states \(L\), with decidable equality and a full order relation \(\leq\). It must be a distributive lattice. The program checks this condition rather than trusting the declaration.
2. A directed relation \(E\) of permitted atomic edits. Each \((x,y)\in E\) must be an upward or downward cover in \(L\): no third state lies strictly between its endpoints.
3. The distinctions and observations that must survive. State equality and the order must be recoverable from the drawing. An additional observation \(o:L\to V\) that must remain fixed is enforced by requiring \(o(x)=o(y)\) on every permitted edge. Several observations can be combined into one tuple. The original application computes or checks this edit predicate before supplying \(E\).
4. An initial state. A default action selects a boundary, not an individual event. If the application has selected a particular elementary event, the interface keeps that event's identity and offers its corresponding one-tick action only when enabled.
5. Optionally, finite monotone traces in \(E\), representing the edits whose gesture cost matters, and a positive integer price \(\lambda\) for each selectable boundary. A trace is entirely upward or entirely downward. Repeating a trace supplies its integer weight.

The promised atomic changes are exactly \(E\). A promised endpoint change is a path in \(E\); reachability is decided by finite graph search. The construction does not infer that all states with equal observation values are mutually reachable.

This is an effective, unbounded family. For example, the divisors of any positive integer form such a lattice under divisibility, with gcd and lcm as meet and join. Finite Boolean lattices and the order ideals of arbitrary finite posets also belong to the family. State counts and the number of derived elementary events have no fixed bound.

The explicit finite input may be much larger than a succinct rule defining it. Complexity claims use the explicit input size. Enumerating all divisors or all ideals is not treated as free preprocessing.

### 2.2 Device primitives

The reusable primitives are:

- a unit cell bearing a semantic label and an occupied/unoccupied bit;
- a straight stack of such cells with a common leading boundary;
- a selectable boundary at an integer tick, including the empty-prefix baseline;
- static directed edges stating dependencies between cell labels;
- a pointer with a captured target and a signed displacement measured in ticks.

No application-specific operation is attached to a coordinate. The device policy is fixed:

> Capture one boundary. Process every tick crossed, in order. A successful tick adds or removes exactly the cell crossed. Stop at the first invalid tick. Keep the captured boundary identity until release.

Dragging across five ticks therefore asks for five adjacent changes. It cannot skip an illegal intermediate state even if the proposed endpoint is legal.

The mathematical state is discrete. The picture snaps between legal tick positions; the raw pointer between ticks does not denote a fractional state. Every committed state during a stroke matters and must obey \(E\). This is an explicit choice of intermediate-state semantics, not a claim of continuous interpolation through a finite state space. Sections 8–9 treat continuous motion separately.

The available drawing designs are **all partitions of the derived events into chains**, with arbitrary translations and spacings satisfying the hit-resolution constraint. The input does not enumerate these partitions. Different partitions change which edits can be made during one captured gesture.

## 3. Deriving the cells, their relations, and their meaning

Let \(0\) be the least state. Derive

\[
P=J(L)=\{j\ne0: j=a\vee b\Rightarrow j=a\text{ or }j=b\}.
\]

These are states of \(L\), identified by their semantic equality, not new arbitrary labels. In a finite lattice, they are exactly the states with one lower cover. Define

\[
I(x)=\{j\in P:j\le x\}.
\]

A cell labelled \(j\) is occupied precisely when \(j\le x\). The predicate is the interpretation of that cell in every frame. The stack order gives its chain comparisons. Static cross-stack arrows give the remaining cover relations in \(P\). The transitive closure of stack comparisons together with these arrows recovers the order on \(P\); an adjacent pair on a stack need not be a cover in \(P\).

### Theorem 1 — exact semantic coordinates

The map \(x\mapsto I(x)\) is an order isomorphism from \(L\) to the order ideals of \(P\). Its inverse is

\[
D\longmapsto\bigvee_{j\in D}j.
\]

Consequently,

\[
x=y\iff I(x)=I(y),\qquad
x\le y\iff I(x)\subseteq I(y),
\]

and a cover edit changes exactly one cell's membership.

**Proof.** Finite induction expresses every nonzero state as a join of join-irreducible states below it: if it is not itself join-irreducible, split it as a join of two strictly smaller states and apply the induction.

A join-irreducible \(j\) is join-prime. If \(j\le a\vee b\), distributivity gives

\[
j=(j\wedge a)\vee(j\wedge b),
\]

so one term equals \(j\). Thus \(j\le a\) or \(j\le b\). For an ideal \(D\subseteq P\), this implies \(I(\bigvee D)=D\): membership in the left side forces membership below some element of \(D\), and downward closure applies. The other composite is the identity by the first paragraph.

If two ideals differ by at least two elements and one is a proper subset of the other, add a minimal element of their difference to the smaller ideal. This gives a strictly intermediate ideal. A difference of one element admits none. Hence covers change exactly one membership bit. ∎

This is the finite distributive-lattice theorem; the extraction and order isomorphism are established mathematics [1, 2]. The gesture synthesis and cost calculation below use it explicitly rather than treating a coordinate encoding as input.

### 3.1 Drawing an individual state

Choose a chain partition

\[
P=C_1\sqcup\cdots\sqcup C_k,
\qquad C_i=(j_{i,1}<\cdots<j_{i,h_i}).
\]

On stack \(i\), occupy its first

\[
r_i(x)=|I(x)\cap C_i|
\]

cells. Put its selectable boundary at tick \(r_i(x)\). The instance picture consists of these occupied cells, their boundaries, and the static dependency edges. It is not a drawing of the full state-transition graph: only the current state's semantic ideal is filled.

The boundary's denotation is the cut

\[
(C_i,r_i(x)),\qquad
I(x)\cap C_i=\{j_{i,1},\ldots,j_{i,r_i(x)}\}.
\]

Before, during, and after a gesture, \(C_i\) is the same chain. The cut rank changes. A sweeping boundary does **not** claim to be the particular event whose cell it crossed most recently. Those are different selections.

If a particular event \(j\) was selected, a static inverse index locates its chain and tick. Addition is available only when \(j\) is the next unoccupied cell; removal only when it is the last occupied cell; the resulting edge must also belong to \(E\). Otherwise that selected event has no permitted one-tick edit at the current state. The interface does not substitute a different enabled event.

The layout is fixed for the editing session. Reoptimizing it is a separate view change. An event selection can be transported by its semantic identity; a boundary selection cannot silently become a boundary of a different chain.

### Theorem 2 — sound actions and exact coverage

For every chain partition, the offered one-tick actions correspond bijectively to \(E\). Every offered gesture preserves the specified observations at every committed intermediate state. A path of \(t\) atomic edits is realizable with at most \(t\) gestures and exactly \(t\) tick crossings; consecutive compatible edits can be grouped.

**Proof.** A proposed tick toggles the next or last cell of its selected prefix. Decode the resulting set using Theorem 1, if it is an ideal, and accept it exactly when its decoded pair belongs to \(E\). Every accepted step therefore satisfies the original predicate and observations.

Conversely, an edge \(x\to y\) in \(E\) changes exactly one event \(j\). If it is an addition, all lower events in its chain belong to \(I(x)\), and no higher event can belong to \(I(x)\). Thus \(j\) is the next cell of its chain. The removal case is the reverse argument. The corresponding boundary tick realizes the edge, and the unique changed event gives uniqueness. Concatenate these one-tick actions along any promised path. ∎

This is the condition making the gesture geometrically consequential:

\[
I(y)\mathbin{\triangle}I(x)
 =\{\text{cell label crossed in that tick}\}.
\]

An arbitrary button update need not obey this equation. A stroke must additionally keep the same chain and process its cells in geometric order.

## 4. Choosing the drawing, with an exact optimum

### 4.1 Why chains are forced under this device policy

The device class permits one printed cell per derived event, each assigned to exactly one prefix stack. It must depict every state, including states outside a particular editing region.

If incomparable events \(a,b\) were assigned to the same stack, the ideals \(\downarrow a\) and \(\downarrow b\) would require, on that stack, one prefix including \(a\) but excluding \(b\), and another including \(b\) but excluding \(a\). Two prefixes are ordered by inclusion, so this is impossible. Comparable events must appear in their semantic order. Every feasible assignment is therefore a chain partition.

This lower bound is specific: duplicated event glyphs, a different device, or a drawing that depicts only a restricted subset of states changes the optimization problem.

### 4.2 Deriving the optimization

Construct a bipartite graph with two copies of \(P\), placing an edge \(a_Lb_R\) exactly when \(a<b\). A matching \(M\) declares that \(b\) immediately follows \(a\) on a stack. Each event has at most one predecessor and one successor. Strict order excludes cycles, so these links form chains. Conversely, every chain partition gives such a matching. Therefore

\[
k(M)=|P|-|M|.
\]

Let \(T\) be the total number of atomic edits in the supplied monotone traces. For each \(a<b\), let \(w_{ab}\) count consecutive edits of \(a,b\) in an upward trace, or of \(b,a\) in a downward trace. Incomparable consecutive events give no such link weight.

Two consecutive edits can retain the same captured boundary exactly when their events are successor neighbors on one chosen chain. If comparable \(a<b\) are consecutive additions, no \(c\) can satisfy \(a<c<b\): before adding \(b\), \(c\) would have to be present, but before adding \(a\), \(c\) could not be present. Removal gives the reverse argument.

Thus the number of gestures for the specified traces is exactly

\[
G(M)=T-\sum_{(a,b)\in M}w_{ab}.
\]

The formula counts maximal same-chain runs, including one start for each trace with at least one edit; a singleton-state trace costs zero. It does not reorder a trace or optimize an unspecified user's behavior.

### Theorem 3 — optimal synthesis

For the objective

\[
\mathcal C(M)=\lambda k(M)+G(M),
\]

an optimal drawing is obtained by maximum-weight bipartite matching with edge weight \(\lambda+w_{ab}\).

**Proof.** Substitute the formulas:

\[
\mathcal C(M)=\lambda|P|+T
 -\sum_{(a,b)\in M}(\lambda+w_{ab}).
\]

The first two terms do not depend on the design. The previous bijection between matchings and feasible stack assignments proves both optimality and completeness of the search. ∎

The program generates the graph from the semantic input and uses an integer primal-dual assignment algorithm. It checks dual feasibility and equality on the selected assignment, which certify optimality. Matching uses \(O(m^3)\) arithmetic operations and \(O(m^2)\) storage for \(m=|P|\); this excludes order recognition, input enumeration, and integer bit costs. With \(N=|L|\), the direct recognition and transition-table construction are finite polynomial work in \(N,m\), using set operations; a loose bound of \(O(N^3+N^2m+Nm^2+m^3)\) expected constant-time set-membership/arithmetic operations suffices for the supplied implementation, excluding the workload and raw input parsing. Add the raw relation-list length and \(O(S+Tm)\) for \(S\) workload entries and \(T\) edits. Set hashing and integer bit costs must be charged in a bit model.

With no workload, all link weights are equal and the procedure minimizes \(k\). A budget of \(K\) boundaries is feasible exactly when a matching has at least \(m-K\) links. A maximum-matching certificate proves impossibility when the budget fails. For a simultaneous budget on boundaries and gestures, enumerate the possible matching cardinalities and optimize their workload weights, or enumerate all matchings; both terminate and decide the finite instance.

Tied optima are actual alternative designs. The implementation chooses one using the supplied identifier order. The set of feasible designs and their costs is invariant under renaming states; a uniquely positioned picture is not claimed to be invariant under every symmetry.

### 4.3 An unbounded comparison with another spatial reading

Take \(P=[p]\times[q]\), ordered coordinatewise, and \(L=\operatorname{Idl}(P)\). One interpretation stacks its rows; another stacks its columns. Both depict the same ideal and admit exactly the same atomic edits.

Starting from the empty ideal, adding the first row in order is a legal \(q\)-step trace. It takes one gesture in the row layout and \(q\) gestures in the column layout. Adding the first column instead takes \(p\) gestures in the row layout and one in the column layout.

For \(R\) copies of the first trace and \(C\) copies of the second:

| Layout | Boundaries | Gestures | Tick crossings |
|---|---:|---:|---:|
| Rows | \(p\) | \(R+Cp\) | \(Rq+Cp\) |
| Columns | \(q\) | \(Rq+C\) | \(Rq+Cp\) |

Their priced costs are \(\lambda p+R+Cp\) and \(\lambda q+Rq+C\). Other chain partitions may beat both; Theorem 3 searches them as well. The comparison holds for arbitrarily large \(p,q\), not only a finite list of supplied pictures.

## 5. Locating, specifying, updating, and command comparison

Use a word-RAM accounting model for the finite tables, with word length sufficient for state/event identifiers. Report bit lengths separately. The display uses cells with fixed hit separation; boundary targets have disjoint hit regions.

| Expense | Frontier drawing | Commands issuing the same changes |
|---|---|---|
| Semantic preprocessing | Derive \(P\), its order, ideals, layout, and transitions | Can reuse exactly the same data |
| Locate a named event | One indexed lookup of its chain/tick, followed by acquisition of that chain's current boundary; an event must be at the boundary to edit it | One indexed lookup or explicit event identifier |
| Specify an atomic edit | Boundary target plus direction and one tick | Event identifier plus add/remove |
| Specify a run of \(\ell\) edits | One acquisition, signed travel of \(\ell\) ticks, one release | A macro naming the same chain, direction, and length can specify the same run |
| Per committed tick | One transition lookup, one semantic state update, one fill toggle, one boundary shift | Identical updates if the same drawing is maintained |
| Selection state | Captured chain identifier; optionally the separately selected event | Command arguments and any retained event selection |
| Recover the original semantic state | The editor maintains its state identifier; decoding a separately presented drawing first reads its occupied bits and then looks up the ideal or joins its labels | Same obligation if using the same derived coordinates |

The transition table can use \(O(Nk)\) entries, or sparse storage proportional to \(|E|\). The supplied certificate is sparse. The replay function revalidates the input and builds a lookup at the start of each call; its per-tick lookup bound applies after that initialization. It stores the original permitted next states, not merely an unchecked geometric approximation. Without that table, checking a dependency or observation is charged to the corresponding original predicate.

The initial drawing uses \(m\) labelled cells, \(k\) frontiers, and the required static dependency edges. Edge crossings do not signify incidence: endpoint labels and stack membership specify incidence. The SVG records the two endpoints in each edge title, and the certificate records the exact order. This is a labelled-incidence recovery guarantee, not a bound on visual edge-tracing effort; an explicit list of cross-stack cover pairs can replace ambiguous wire routing. A rectangular layout has extent \(k\) by \(1+\max_i h_i\) tick units, before label widths and routing margins. There can be \(O(m^2)\) dependency edges; their construction, storage, and visual occupation are charged. A tick changes one fill and one frontier, without recoloring every other action's enabled status. If a source-state caption is displayed, its text must also be refreshed and its character writes charged. The bundled static SVG renderer constructs a complete image on each call; its transitive-reduction scan costs \(O(m^3)\) before writing the SVG. The per-tick bound describes an incremental renderer with geometry and dependencies precomputed, not repeated execution of that static renderer.

One absolute pointer acquisition is an input operation, not zero information. For \(k\ge1\), selecting among \(k\) equally possible boundaries conveys at least \(\log_2 k\) bits. Selecting a target tick among \(h_i+1\) positions conveys additional position information. For \(B\ge2\), a device permitting only \(B\)-way decisions needs at least \(\lceil\log_B k\rceil\) such decisions for arbitrary target acquisition. An unbounded family requires growing display extent, zooming, paging, or extra selection steps on a fixed-resolution screen.

An atomic command per event uses \(T\) commands on the workload, whereas the frontier layout uses \(G(M)\) acquisitions. A command language with the same chain macro can match \(G(M)\). A command accepting a target state can initiate a longer legal path in one invocation, after paying for target specification and path computation; it must still perform and maintain every required intermediate state. If intermediate states are declared irrelevant, the semantic task has changed.

Consequently, there is no proved universal speed advantage for dragging. The proved results are the minimum priced objective under the chosen device rules, exact workload gesture cost, and the equation linking geometric crossing to semantic change. Minimum frontier count by itself is a separate objective, obtained when no workload is supplied; a weighted optimum may deliberately use more frontiers to reduce gesture starts. No empirical usability or visual-search claim is needed.

## 6. Effective failure and selection criteria

The construction gives checkable answers rather than silently changing the task:

| Condition | Outcome |
|---|---|
| Input does not yield a finite distributive order | Reject it from this family; exhibit the failed order/ideal check |
| A requested atomic change is not a cover | It is outside the one-cell atomic contract; a path can be requested separately |
| Selected event is not at an enabled boundary | No offered atomic action on that event; preserve its identity |
| Tick would violate the original observation or dependency | Clamp at the last legal tick |
| Desired endpoint is unreachable in \(E\) | A reachable-state set closed under \(E\), excluding the target, is a finite obstruction certificate |
| Too few boundaries for the complete state family | Maximum-matching bound certifies failure under the prefix-device rules |
| Several optimal layouts or enabled targets exist | Choose a layout before interaction; select a target explicitly; do not rebind an ongoing gesture |

A failed family-recognition check is not a theorem that no drawing exists. For example, moving to a different cell geometry or weakening the requirement to depict every state may permit an interface. The exact obstruction is the stated family/device contract.

## 7. When selections require memory

Let \(B\) be the semantic state space. Define \(S\) to be the pairs \((x,s)\) where \(s\) is a legal selected witness at \(x\), and let \(\pi(x,s)=x\). This definition is semantic: for a polynomial, \(s\) may be a root; for the discrete construction, it may be a static event or a particular chain cut.

A compatible witness at the endpoint answers “what may be selected now?” Tracking answers “where did this actual initial selection go along the actual input path?” These are different relations.

### Theorem 4 — endpoint reconstruction for finite coverings

Suppose \(\pi:S\to B\) is a finite covering over a path-connected, locally path-connected operating region \(U\), and every path in \(U\) is admissible. Fix an initial \((x_0,s_0)\).

There is a continuous endpoint-only rule extending that initial selection and agreeing with every path transport **if and only if every loop at \(x_0\) transports \(s_0\) to itself**.

**Proof.** A rule agreeing with all transports must give the same value at both ends of a loop. Conversely, define the value at \(x\) by lifting any path from \(x_0\) to \(x\). If two paths gave different results, following one and the reverse of the other would produce a loop moving \(s_0\). The rule is therefore well defined. In a path-connected evenly covered neighborhood it is one local inverse of \(\pi\), so it is continuous. Unique path lifting supplies the transport used here [3]. ∎

This proves the following decisions.

- **Use memory:** retain the lifted selection. If the initial selection's monodromy orbit has size \(r\), histories returning to the same state can demand \(r\) distinct outputs. They need at least \(r\) distinguishable selection states, or \(\lceil\log_2r\rceil\) bits. These values also suffice as sheet data in known local charts, together with the current semantic state and online path transport. This is not a bound on numerical precision or a promise of a single global sheet numbering.
- **Restrict the operating region:** choose a region whose loops fix the selected sheet. Simply connected covering regions suffice, but are not necessary.
- **Expose a choice:** ask for a new witness or an outgoing branch when the semantics permit reselection. Record that it is a new choice.
- **Certify an obstruction:** exhibit two admissible histories with the same endpoint and different required selections. No endpoint-only rule can implement both.

For a finite state graph with bijective edge transports on finite selection sets, these conditions are decidable directly. Traverse the graph of pairs \((x,s)\) reachable from \((x_0,s_0)\). An endpoint-only rule exists exactly when at most one reachable pair lies above each \(x\). Two pairs over one state give paths witnessing failure. This finite procedure also counts the required alternatives. No supplied screen projection is needed.

If the gesture grammar excludes some paths or their reverses, compare admissible histories directly; do not apply the unrestricted-loop criterion without its hypotheses.

### 7.1 A collision can leave an actual branch undecided

Consider

\[
p_t(z)=z^2-t^2,\qquad -1\le t\le1.
\]

Select \(-1\) at \(t=-1\). Both \(s_1(t)=t\) and \(s_2(t)=-|t|\) are continuous roots. They agree on the entire past \([-1,0]\), then differ for \(t>0\). Thus complete incoming history does not uniquely determine continuation under a continuity-only rule at the collision.

Memory addresses distinct histories; it does not distinguish two continuations with identical histories. Here one must exclude the collision, add an outgoing choice or stronger continuation rule, or report ambiguity. Analytic continuation would be an additional rule. Sorting the current roots is merely a selection rule unless it agrees with the required transport.

## 8. The quadratic control, derived from coefficient semantics

Write

\[
p(z)=z^2+az+b=(z-r)(z-c).
\]

If \(z-c\) must stay fixed, then

\[
b=-c^2-ac,\qquad a=-(r+c),\qquad b=rc.
\]

Thus the legal coefficient states lie on an affine line, and the moving factor supplies a coordinate \(r=-a-c\) on that line. Plotting its zero gives a directly movable point. The root position is derived from factor preservation; it was not supplied as a screen coordinate.

For a simple root, differentiation gives

\[
\dot r=-\frac{r\dot a+\dot b}{2r+a}.
\]

Changing \(b\) alone moves both simple roots. Changing \(a\) alone moves a nonzero simple root; the exceptional fixed root \(0\) occurs when \(b=0\). A coordinated coefficient control satisfying \(\dot b=-c\dot a\) does preserve \(c\). Thus coefficient controls are not inherently incapable; uncoordinated sliders generally implement the wrong requested change.

### 8.1 All intermediate states of the three-stroke loop

Keep persistent labels \(A,B\) initially at \(-1,1\). The active drag target changes between strokes; \(A\) remains the witness whose history is being tracked even while \(B\) is moved. Each row below uses its own \(t\in[0,1]\).

| Stroke | \(A(t)\) | \(B(t)\) | \(a(t)\) | \(b(t)\) |
|---|---|---|---|---|
| 1 | \(-1+(1+i)t\) | \(1\) | \(-(1+i)t\) | \(-1+(1+i)t\) |
| 2 | \(i\) | \(1-2t\) | \(2t-1-i\) | \(i(1-2t)\) |
| 3 | \(i+(1-i)t\) | \(-1\) | \((1-i)(1-t)\) | \(-i-(1-i)t\) |

The fixed factor is respectively \(z-1\), \(z-i\), and \(z+1\). It changes between strokes; no single factor is fixed around the entire loop.

The difference \(A-B\) follows

\[
-2\longrightarrow-1+i\longrightarrow1+i\longrightarrow2.
\]

Its magnitude is at least \(1\), so every intermediate polynomial is square-free. Its argument decreases by \(\pi\), so the discriminant \(a^2-4b=(A-B)^2\) winds clockwise once around zero. The coefficient endpoints are both \((a,b)=(0,-1)\), but

\[
(A,B):(-1,1)\longmapsto(1,-1).
\]

A constant coefficient path has those same endpoints and leaves \(A=-1\). This pair of histories is a complete endpoint-only obstruction.

The endpoint recovers the polynomial and the unordered root set \(\{-1,1\}\). It cannot recover whether the initially selected root finished at \(-1\) or \(1\). The specified loop together with the initial selection does recover it: it finished at \(1\). Returning “the smaller root” would choose a new compatible root.

### 8.2 Real roots and complex roots

For square-free real-rooted polynomials, write the roots

\[
r_1<\cdots<r_n.
\]

Their order cannot change without collision. Each rank is a continuous endpoint-readable name. The index of an arbitrary user-selected root still must be retained; what disappears is extra history ambiguity for a fixed rank.

For distinct complex roots, choose disjoint small disks about the roots. Sufficiently small coefficient changes leave exactly one root in each disk; the selected-root relation is therefore an \(n\)-sheeted covering. One justification is to choose each circle with \(\min|p|>0\): small coefficient perturbations have smaller modulus on the circle, so the argument principle preserves the one-root count. The unique root in each disk varies continuously, since any convergent subsequence must limit to the original root. This supplies the local sheets; the zero-count step is Rouché's theorem [4].

The three-stroke exchange, translated and scaled between adjacent real roots while other roots stay farther away, realizes adjacent transpositions. These generate all permutations at an all-real base configuration. The same conclusion holds at any complex configuration: choose temporary sites disjoint from both the starting roots and distinct real target sites; move roots one at a time to the temporary sites, then to the real sites, using the two-segment construction of Section 8.3. This supplies a collision-free connecting path. Conjugating the real-base loops by that path and its reverse transports the full permutation action back to the original configuration. Therefore one fixed initial selected root has \(n\) possible transported values over the same coefficient endpoint, and a complete initial labeling has \(n!\). The corresponding discrete memory lower bounds are

\[
\lceil\log_2 n\rceil
\quad\text{and}\quad
\lceil\log_2(n!)\rceil.
\]

For quadratics, restricting to a region on which the nonzero discriminant admits a continuous square root gives coherent labels. For example, exclude the nonpositive real ray in the discriminant plane. The exact criterion is that every allowed discriminant loop have even winding, not that the region be simply connected.

### 8.3 Number of gestures and a second unbounded locality comparison

For monic degree \(n\), select a root \(r\), let \(Q=p/(z-r)\), and preserve \(Q\). Replacing \(r\) by \(w\) gives

\[
p_w=(z-w)Q=p+(r-w)Q. \tag{1}
\]

A straight root gesture is legal exactly when its segment avoids every zero of \(Q\). Over \(\mathbb C\), any permitted distinct endpoint can be reached in at most two straight strokes: choose an auxiliary point outside the finitely many real lines through either endpoint and a fixed root. Both resulting segments avoid the fixed roots. If the direct segment is blocked, two strokes are necessary under the straight-stroke grammar. A Gaussian-rational auxiliary point can be found by enumeration because a finite union of real lines does not exhaust the plane.

Over \(\mathbb R\), the selected root must stay in its current interval between fixed roots. Within that interval one stroke suffices; outside it no continuous collision-free motion preserving \(Q\) exists.

For \(n\) distinct positive roots, every coefficient of the degree-\(n-1\) polynomial \(Q\) is nonzero: it is a signed positive elementary symmetric sum. Equation (1) therefore changes all \(n\) nonleading coefficients whenever \(w\ne r\). A root plot changes one point. A coefficient plot displaying one independent mark per coefficient changes \(n\) marks. This is a sharp one-mark-versus-\(n\)-mark locality distinction on an unbounded family.

It is not an arithmetic speedup when coefficients must also be maintained: synthetic division and the coefficient update need \(O(n)\) field operations, and an explicit coefficient array needs \(n\) changed writes in this example. A command with the same cached roots can also change one root record. Root isolation from the original coefficients, target acquisition, exact-value storage, and root separation/zoom are additional expenses. No uniform bit-complexity bound is claimed here.

The data path is effective for algebraic coefficients and algebraically specified gestures. For the supplied control, every coefficient and waypoint is Gaussian rational, and all checks are exact. Arbitrary uncomputable complex numbers are not inputs to the replay program.

## 9. Two further controls against overgeneralization

### 9.1 A different invariant favors an evaluation drawing

Let

\[
p(z)=(z-2)(z-3)(z-4)=z^3-9z^2+26z-24
\]

and preserve the two observations \(p(0)=-24\), \(p(1)=-6\). Subtracting these constraints from another monic cubic forces

\[
q_t(z)=p(z)+t z(z-1).
\]

A drawing of the values at \(0,1,2\) moves one mark, since only \(q_t(2)\) changes. These three samples determine a monic cubic: the difference of two such cubics has degree at most two, and vanishing at three distinct sample points forces that difference to be zero. A coefficient drawing moves two marks. A root drawing moves all three roots for every \(t\ne0\), because a common root of \(p,q_t\) would have to be \(0\) or \(1\).

For \(0\le t\le1/100\), values at \(3/2,5/2,7/2,9/2\) have signs \(-,+,-,+\). The exact checker verifies the signs at both ends of this coefficient segment; affine dependence on \(t\) preserves them throughout. Three disjoint sign-change intervals give three distinct real roots at every time. This is a legal continuous path, not an endpoint-only test.

The final coefficients, in ascending order, are

\[
(-24,\;2599/100,\;-899/100,\;1).
\]

Thus roots are not always the locally best visible coordinates. The preference depends on the requested invariant and the mark policy. This control is an additional algebraic check; the held-out test of the **same generic synthesis procedure** is the arithmetic lattice test in Section 10.

### 9.2 Local preservation and loop selection can differ even with two marks

Let a semantic state be a real symmetric \(2\times2\) rank-one projector \(P\): \(P^2=P\), \(\operatorname{tr}P=1\). Select witnesses satisfying \(\|u\|=1\) and \(Pu=u\). These eigenvalue-one witnesses are \(\{u,-u\}\), and \(P=uu^\top\).

Moving a selected \(u\) on the unit circle preserves the projector equations and forces the partner to move to \(-u\). Requiring the partner to remain fixed permits no nonconstant motion. The path \(u(t)=(\cos\pi t,\sin\pi t)\) returns the projector while exchanging the selected unit-vector witnesses.

Linear interpolation between \(\operatorname{diag}(1,0)\) and \(\operatorname{diag}(0,1)\) has midpoint \(I/2\), whose square is \(I/4\); it fails the semantic constraint despite legal endpoints. This separates the permitted local motion, preservation throughout the motion, and selection identity around a loop.

## 10. Fresh specification, replay, and independent checks

### 10.1 What was withheld

The generic compiler was frozen before the independent test author chose the arithmetic instance. Its SHA-256 is

```
422b5b2d1ac470352ba970bc1e42ce37a67808dff1d5b57bf8bbd09bf85f9f30
```

The fresh specification was:

- states: positive divisors of \(720\);
- equality: equality of integers;
- order: divisibility;
- atomic edit: multiply or divide by one prime, while remaining a divisor of \(720\);
- fixed observation: \(\gcd(d,12)\);
- initial state: \(12\);
- boundary price: \(\lambda=2\);
- workload: \(12,24,48,144,720\); its reverse; and \(12,36,180,360,720\).

The model adapter supplied the explicit state/order/edit tables and traces. It supplied no prime-exponent coordinates, cell assignments, stack choices, positions, or gesture dictionary. The frozen compiler has no prime-factor or divisibility recognizer. The source hash is checked by the replay verifier.

The compiler derived the seven events

\[
2,3,4,5,8,9,16
\]

and chose the three chains

\[
(2,4,8,16),\qquad (3,9),\qquad(5).
\]

Their initial occupied-prefix lengths are \((2,1,0)\). Directly reading the occupied labels gives \(\operatorname{lcm}(2,4,3)=12\). Each tick adds or removes the indicated prime-power divisibility predicate; it is not supplied as an exponent-field control.

### 10.2 Recorded checks

The independent checker recomputes divisors, primality, prime quotients, gcd, lcm, and divisibility from integers. It does not call the compiler's ideal-recovery or matching routine to establish correctness.

| Check | Result |
|---|---:|
| Distinct original states with distinct decoded pictures | 30 |
| Original directed permitted edits, all and only offered | 74 |
| State/chain/direction one-tick attempts checked | 180 |
| Chain partitions independently enumerated for optimality | 30 |
| Optimal chain partitions | 1 |
| Chosen boundaries | 3 |
| Workload tick crossings | 12 |
| Workload gesture starts | 9 |
| Priced objective | \(2\cdot3+9=15\) |

The arithmetic verifier also rejects four altered certificates: an omitted edit, a wrong crossed cell, an incorrect fill set, and a false objective value. Both normal and optimized Python execution preserve these checks because they use explicit exceptions. The root verifier, which uses assertions, explicitly refuses optimized execution rather than reporting success with its checks removed.

This is a fresh, nonvisual specification evaluated after the algorithm was frozen. It is a constructive transfer check, not a claim about statistical generalization from an independently sampled population of tasks.

### 10.3 Replay including a blocked intermediate tick

Chain indices below start at zero.

| Captured chain | Requested signed ticks | Actual states committed |
|---:|---:|---|
| 0 | +2 | \(12\to24\to48\) |
| 1 | +1 | \(48\to144\) |
| 2 | +1 | \(144\to720\) |
| 0 | −3 | \(720\to360\to180\), then blocked |
| 1 | −1 | \(180\to60\) |
| 2 | −1 | \(60\to12\) |

The blocked proposed step \(180\to90\) has prime quotient \(2\), and \(90\mid720\), but

\[
\gcd(180,12)=12\ne6=\gcd(90,12).
\]

The gesture stops before changing that observation. Subsequent explicitly selected gestures still work. The complete committed state trace is

\[
12,24,48,144,720,360,180,60,12.
\]

### 10.4 Exact layout trade-off checked separately

For \(P=[2]\times[3]\), take the full six-edit column-major trace, repeated \(C\) times. Any drawing needs at least two chains because \((2,1)\) and \((1,2)\) are incomparable.

The two joins between successive columns in this trace edit incomparable events, forcing at least three gestures per trace. Attaining exactly three keeps each two-event column in one chain. No chain can include two whole columns, because each such pair gives an incomparable cross pair. Therefore three gestures require at least three chains.

Two chains can attain four gestures:

\[
C_1=((1,1),(2,1),(2,2)),\qquad
C_2=((1,2),(1,3),(2,3)).
\]

The trace's chain indices are \(1,1,2,1,2,2\). More than three chains cannot beat the three-gesture lower bound. The exact optimal cost is consequently

\[
\boxed{\min\{3\lambda+3C,\;2\lambda+4C\}}.
\]

Three chains win when \(C>\lambda\); two win when \(C<\lambda\); both are optimal at equality. `grid_check.py` checks all three regimes against the original ideal-set edit relation. It also checks row-major and column-major workloads on square grids of side 2, 3, and 4: the procedure derives the corresponding distinct row or column layouts, each attaining the proved lower bounds of \(n\) chains and \(n\) gestures. The general proofs, rather than these finite checks, establish the unbounded result.

### 10.5 Reproduction

Extract `Q125-replay.zip`, enter its directory, and use Python 3.10 or later. No third-party Python packages are required. `python verify.py` runs the complete check sequence, including deliberate rejection cases; the individual commands are:

```sh
python lattice_synth.py --input heldout_spec.json --output regenerated_cert.json --svg regenerated.svg
python heldout_check.py --certificate regenerated_cert.json
python root_check.py --input quadratic_loop.json --output regenerated_root_report.json
python grid_check.py
```

`heldout_check.py --write .` regenerates the fresh input tables, drawing, certificate, replay, and arithmetic report. The first command can also accept any other explicit finite distributive input with the documented fields. `allowed` defaults to both directions of all cover edges; `traces` defaults to empty; `frontier_price` defaults to 1. State identifiers are strings. A full reflexive/transitive `leq` relation is required.

The program exports `synthesise(spec)`, `render_svg(certificate,state)`, and `replay(certificate,spec,start,gestures)`. Each replay gesture is `[chain_index,signed_tick_count]`. The source is complete: no additional handler, checker, or synthesis routine must be supplied.

`root_report.json` records the exact three-leg factor-preserving loop, the cubic whole-path sign certificates, and finite regressions of the degree-\(n\) coefficient-write formula for every \(2\le n\le24\). The loop checker uses algebraic coefficient identities and an exact segment-incidence decision, not numerical samples of the trajectory.

The accompanying in-conversation drawing uses the verified arithmetic certificate. Its draggable frontiers apply the same per-tick transition policy; keyboard up/down moves the focused frontier by one tick. The replay files remain the portable, independently checked record of those actions.

## 11. Relation to the supplied references and closure of the request

The supplied drag-comparison engine starts with a finite list of candidate encodings [5]. Here the derived event set and the feasible chain-link graph are outputs of the semantic input; maximum-weight matching searches all prefix layouts admitted by the chosen device policy.

The continuous-control reference starts with a supplied realization/control map [6]. Here the semantic selection relation first identifies what a root witness means; the covering criterion then identifies what an endpoint can recover and what transport must retain. The affine-observation reference derives necessary atomic edits under fixed readings [7]. Here the original edit relation is retained exactly, while the new synthesis step derives selectable cell boundaries and optimizes how a gesture groups those edits.

| Requested obligation | Resolution |
|---|---|
| Effective family, equality, changes, preserved information | Section 2 |
| No supplied candidate drawing, handles, or control dictionary | Sections 2–4; frozen nonvisual test in 10.1 |
| Construct the picture and selectable marks | Theorem 1, Section 3.1, SVG renderer |
| Interpret selection before, during, and after an action | Section 3.1 and Section 7 |
| Preserve required information on all offered actions | Theorem 2; arithmetic transition equality check |
| Realize every promised change and state gesture extent | Theorem 2; Sections 4, 8.3, and 10.3 |
| Distinguish tracking from a new compatible choice | Theorem 4 and the collision counterexample |
| Memory, region restriction, explicit choice, obstruction | Sections 6–8 |
| Compare with commands and another spatial interpretation | Sections 4.3, 5, 8.3, 9.1, and 10.4 |
| Charge locating, specifying, maintenance, and selection | Section 5 and the polynomial maintenance calculation |
| State the mathematical locality/device constraint | Section 2.2 and Theorem 2's symmetric-difference equation |
| Construction and selection theorem on an unbounded family | Theorems 1–3 and the grid families |
| Fresh specification through the same procedure | Section 10.1 |
| Replayable input and original-relation checks | Section 10.5 and the complete executable bundle |
| Quadratic control and endpoint limitation | Section 8 and `root_check.py` |

All of these obligations are discharged under the declared family and device policies. The boundaries on the claims—discrete tick semantics, the prefix-device optimum, explicit input size, root separation, and finite-cover hypotheses—are conditions of the results, not unresolved conjectures.

## References

1. Matthew Doty, **Birkhoff's Representation Theorem for Finite Distributive Lattices**, Archive of Formal Proofs, 2022. Machine-checked statement and proof of the order-ideal isomorphism. <https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html>
2. Mark Siggers, **On the representation of finite distributive lattices**, arXiv:1412.0011, revised 2016. Includes the relation between chain decompositions of join-irreducibles and embeddings in products of chains. <https://arxiv.org/abs/1412.0011>
3. Allen Hatcher, **Algebraic Topology**, revised covering-spaces chapter, Section 1.3; path lifting, the lifting criterion, and unique lifts. <https://pi.math.cornell.edu/~hatcher/AT/ATch1.3rev.pdf>
4. Jeremy Orloff, **18.04 Topic 11: Argument Principle**, MIT OpenCourseWare, Section 11.2.3, Rouché's theorem. Supplies the local one-root-per-disk argument used in Section 8.2. <https://ocw.mit.edu/courses/18-04-complex-variables-with-applications-spring-2018/resources/mit18_04s18_topic11/>
5. DiagramaticMaximaliism, **Choose a drag representation**, commit `90b430f`. <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/dragology/README.md>
6. DiagramaticMaximaliism, **Interaction**, especially Section 9, commit `90b430f`. <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/docs/domain-problems/interaction.md>
7. DiagramaticMaximaliism, **Derive local edits from the readings they must preserve**, commit `90b430f`. <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/docs/domain-problems/affine-observation-edits.md>

The matching objective, gesture proofs, arithmetic oracle, and polynomial replay calculations are given explicitly above and in the executable files. No novelty claim is made for the established lattice or covering-space theorems.
