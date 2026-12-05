# Q182 round 04 — Discover the dependency, then draw the repair

## Result

The design principle is to retain the exact relation among choices until a native argument proves that a dependence can be removed. The decisive figure should perform the remaining compatibility or coverage step, with a decoder returning a native witness. A collection of separate successful choices is not such a decoder.

The independent brief supplies a Boolean permission table and asks for distinct permitted tokens for four requests. Its permitted-token sets overlap. Analysis derives a different visual argument from the previous round's disjoint packing: an occupied token refers to exactly one current owner, so repairing one proposed choice displaces the next request. That dependency generates a directed route. If every possible continuation fails, the same construction generates a closed region whose exact ownership pairing contradicts the native hypothesis.

The reader can use the drawing to obtain a new simultaneous assignment, including a case requiring all three earlier assignments to change. The proof covers every legal table, and extends uniformly to arbitrary finite request and token sets. Changes of hypothesis and of permitted information produce distinct failures. The package includes an actual figure, an operable reader, complete code and an independent exhaustive audit.

This is a discovery of the appropriate established proof device from a native brief, not a claim to have invented the matching theorem or a new matching calculus.

## 1. Procedure and applicability fixed before the brief

The frozen file is `Q182-04-procedure.md`, SHA-256:

    3ef14c1831ad9b5f3fef1d164ed5c06b85cd07d54db9d200c8495fc23aa443bb

It accepts explicit finite native domains, decidable laws and targets, and exact declarations of which inputs each required choice may use. Its semantic baseline is a joint strategy. For each existential output and each permitted input valuation, introduce one function-table entry; all uses of that entry refer to the same value. Instantiate every legal input and conjoin the resulting obligations. A satisfying assignment is exactly a permitted strategy. The number of entries and assignments is finite, so exhaustive checking supplies a complete, potentially expensive baseline.

One operational wording in the frozen file requires correction: it says the procedure rejects nonterminating source definitions. There is no total termination test for unrestricted programs. The effective applicability test uses complete finite tables, or definitions in a checked total language or accompanied by checked termination evidence. A resource timeout gives no mathematical verdict. This correction does not alter the independent test, which supplies the complete sixteen-entry tables. The frozen file is retained unchanged so the provenance is explicit.

For ordinary quantified prefixes, the function translation assumes nonempty quantified sorts; empty-sort vacuity must first be normalized. The independent brief has nonempty sorts. The general finite matching construction below separately handles empty request and token sets. `Q182-04-semantic-lemmas.md` gives the full strategy, compatibility, observation and continuation proofs.

The baseline does not select a useful picture. The next steps are:

1. Test proposed independence or compression against the exact joint relation. A relation equals a natural join of proposed projections only if the overlap values suffice to recover every global constraint.
2. Derive a constructive certificate from native laws: a common choice, an invariant, a complete case split, a reversible repair, or another proved operation. Preserve witness reconstruction through every change.
3. Choose a physical relationship that exposes the certificate's decisive step. Charge that convention and all mathematics the reader must learn.
4. Check a fresh native input and a close hypothesis, dependency or observation change. When a coarser view fails, exhibit the incompatible native possibilities it identifies.

The procedure guarantees an exact finite fallback, not a short elegant picture for every source. The substantive test must actually derive a smaller constructive relationship. In this run, that relationship is derived in Section 3 and proved in Section 5; it is not assumed in the applicability test.

### Physical resources and provenance

The page offers labelled marks, distinct shapes, directed lines, exact endpoint incidence, marked alternatives and finite tables. A reader can compare labels, trace a directed route and change finitely many marked pairs. Crossing lines have no incidence unless their common endpoint is a labelled node. Length, angle, proximity and colour carry no mathematical premise here.

An independent agent read and verified the frozen procedure, then supplied the exact native brief. The procedure was known; this was not a blinded historical experiment. The brief supplied no proof, target geometry, graphical correspondence, or decomposition into independent obligations. Its separate audit was withheld until the constructor had derived the route, reassignment and closed-region proof.

The source files are `Q182-04-independent-brief.md` and `Q182-04-independent-inputs.json`. Their hashes are respectively:

    0e28e5f81bdd2e747c1b16e257f7a7c589c9741db37fc4460b8642b379830920
    d52b729bb4479ed11f7367b884c3a7171d841937b17349045cdd5cf2cab518f7

## 2. The independent native obligation

Requests are $R=\{a,b,c,d\}$ and tokens are $T=\{0,1,2,3\}$. A complete Boolean table $A$ gives the permitted pairs: $A(r,t)=1$ means request $r$ may receive token $t$.

For a request set $I$, define

\[
N_A(I)=\{t\in T:\exists r\in I\;A(r,t)=1\}.
\]

Repeated reference to one token label contributes one member to this set. The class premise is

\[
H(A):\quad \forall I\subseteq R,\quad |N_A(I)|\ge |I|.
\tag{1}
\]

The claim is

\[
\forall A\;\bigl(H(A)\Rightarrow
\exists f:R\to T\;[\forall r\;A(r,f(r))=1\ \land\ f\text{ injective}]\bigr).
\tag{2}
\]

All four values belong to one function $f$. Each may depend on the entire table $A$. The input is not a graph; it is the complete sixteen-entry table. Native evidence is exact evaluation of its entries and of the displayed finite predicates. No symbolic proof is supplied.

The illustrated input has permitted rows

\[
A_0:
\quad a:\{0,1\},\quad b:\{0,1\},\quad
c:\{0,2\},\quad d:\{1,3\}.
\]

The unfamiliar input is

\[
A_1:
\quad a:\{0,1\},\quad b:\{1,2\},\quad
c:\{2,3\},\quad d:\{0\}.
\tag{3}
\]

The source also supplies changes of hypothesis, observations and permitted dependencies. These are analyzed below.

## 3. Derive the visual relationship from the obligations

### 3.1 Why separate row choices do not work

Each request needs a permitted token, but injectivity couples different requests through token identity. Four row lengths, or a successful choice in each row considered separately, discard that identity. Even pairwise intersection cardinalities can discard the relationship required for a simultaneous assignment; Sections 7–8 give exact controls.

A valid intermediate assignment is an injective partial function

\[
\mu:P\to T,\qquad P\subseteq R,
\quad A(r,\mu(r))=1.
\tag{4}
\]

Suppose an unassigned request wants token $t$. If $t$ is not used, it can be assigned. If $t$ is used, injectivity determines **one owner**, $\mu^{-1}(t)$. The attempted choice therefore creates one exact dependency: that owner must move before the new request can keep $t$.

This is the point at which a route becomes justified. It is derived from permission and unique ownership, not chosen because the table happens to look like a graph. Repeating the repair yields alternating types of step:

- From a request to a token it permits but does not currently receive.
- From an occupied token to its uniquely determined current owner.

The first step may branch. The second may not. Distinct paths are alternatives for repairing the same partial function, not independent existential assignments that can be combined freely.

### 3.2 Construct the picture locally

Give each request one labelled circle and each token one labelled rounded square. For every permitted pair draw exactly one directed connection:

\[
r\longrightarrow t\quad\text{if }A(r,t)=1\text{ and }(r,t)\notin\operatorname{graph}(\mu);
\qquad
t\longrightarrow r\quad\text{if }(r,t)\in\operatorname{graph}(\mu).
\tag{5}
\]

Here $\operatorname{graph}(\mu)$ is the set of currently selected request/token pairs; it has no pair for an unassigned request. No connection is drawn for a zero table entry. The reverse arrow is a reference to the current assignment's unique owner, not permission to choose another owner.

This translation examines only a table entry and the current assignment. It does not compute a complete solution and then draw it. The endpoint identities retain the exact dependence that row and intersection counts discarded. Layout may change while labelled endpoints and directions remain fixed.

It is lossless for the native pair $(A,\mu)$. A pair is permitted exactly when its incidence is drawn in either direction, and it is selected exactly when the arrow points from its token to its request. Retaining every labelled node also retains zero rows and unused tokens. Thus the picture has an exact inverse decoder before any global witness is found.

The choice of geometry is consequential: separate bars would make tokens from different rows appear independently available; these common labelled endpoints force every proposed use of a token to encounter its actual owner. The direction change records the operation needed to repair that conflict.

### 3.3 Why a single route is a complete form of repair

Suppose any permitted injection $\nu$ assigns exactly the requests already assigned by $\mu$, together with the new root. Compare the two sets of selected pairs and remove pairs on which they agree. Each request or token has at most one remaining $\mu$-pair and one remaining $\nu$-pair. The union therefore has degree at most two, with alternating pair types along each route.

The root has exactly one pair, from $\nu$. Following it and alternating pair types cannot close into a cycle: the root has degree one, and no visited internal label permits a branch. Every other assigned request has either zero or two pairs, so the route cannot end at a request. It ends at a token with a $\nu$-pair and no $\mu$-pair, hence at a token free under $\mu$. Reversing this route alone gives a valid extension; other changes made by $\nu$ can be discarded.

This conditional lemma derives the completeness of the route form from the functional and injective obligations. It does not assume an extension exists, and the constructor does not receive $\nu$. The closed-region argument next proves that a route exists under the native law.

### 3.4 Discover the second possibility

Following one unsuccessful branch does not refute the claim. The reader must expose every permitted continuation from every reached request. If no free token is reached after that process closes, the result is a boundary with no permitted escape. Its ownership arrows pair all reached tokens with all reached requests except the unassigned root.

Closure means that no directed residual arrow leaves the reached set. Incoming arrows from unreached requests are permitted; the underlying incidence graph need not be disconnected. The separation visible in the supplied failed example is incidental.

The resulting one-request deficit is useful only after exact closure and ownership have been established. It is not a marginal count substituted for the missing dependencies. Thus the native analysis selects two related visual relationships: a reversible route for success and an exact closed region for failure.

## 4. The figure and its reader construction

![A locally derived reassignment route and a closed-region obstruction](Q182-04-construction-figure.png)

The reader receives the native question, table, conventions and construction below. The long derivation and the producer's search history are not reader input.

1. Start with an empty permitted partial assignment, or inspect a supplied valid one.
2. Choose an unassigned request and mark it as the root.
3. Expand a reached request by inspecting every outgoing permission arrow. For each newly reached token, stop if it is free; otherwise follow its unique ownership arrow and mark that request. Retain a predecessor only on first reaching a label.
4. If a free token is reached, trace predecessors back to the root and reverse selection along that simple route. This gives a new permitted partial assignment with one additional request assigned.
5. If every reached request has been expanded without finding a free token, inspect the closed region. Its marked request and token labels identify an explicit violation of (1).
6. Repeat after each successful reassignment until every request is assigned. Read the final function directly from the selected pairs.

The interactive reader permits editing any $4\times4$ table and constructing an assignment from the empty state or the supplied provisional state. Its expansion controls use the local rule (5). They do not load a precomputed global witness. The static figure displays the same operation on the independent transfer case.

### Unfamiliar input: a repair requiring all earlier choices to move

For (3), take the valid provisional assignment

\[
\mu(a)=0,\quad\mu(b)=1,\quad\mu(c)=2,
\]

with $d$ unassigned. The locally generated route is

\[
d\to0\to a\to1\to b\to2\to c\to3.
\tag{6}
\]

Every other step is a reference to a current owner. Token $3$ is free. Reversing selection gives

\[
f(a)=1,\quad f(b)=2,\quad f(c)=3,\quad f(d)=0.
\tag{7}
\]

All four values are permitted and pairwise distinct. The route itself establishes the required compatibility: every intermediate token passes from its current owner to the preceding request, and the final token has no owner to displace.

The before and after assignments are different functions, $\mu$ and $\mu'$. The construction does not give one logical variable two simultaneous values. Its final output is one function $f$; intermediate assignments are provisional and may be revised under the original dependency contract.

## 5. Why the same construction covers every legal instance

The following proof works for arbitrary finite $R,T$, including unequal sizes. It is independent of the placement of the displayed labels and of the illustrated route length.

### 5.1 Reversing a simple route preserves the complete obligation

Let a route to a free token be

\[
r_0,t_0,r_1,t_1,\ldots,r_k,t_k,
\]

with all labels of each sort distinct. Its directions mean that $r_0$ is unassigned, every $r_i$ permits $t_i$, $\mu(r_i)=t_{i-1}$ for $i\ge1$, and $t_k$ is unused. Set

\[
\mu'(r_i)=t_i\quad(0\le i\le k),
\qquad
\mu'(r)=\mu(r)\quad\text{for other assigned }r.
\tag{8}
\]

Every new pair is permitted. The new route tokens are distinct. Each occupied token $t_i$, $i<k$, had the listed owner $r_{i+1}$, so no request outside the route uses it. The final token was free. Therefore the new route values do not conflict with unchanged values outside the route. Exactly the formerly unassigned request $r_0$ is added to the assignment's domain.

Marking a label on first discovery gives a predecessor tree and hence a simple route. Cycles or repeated possible repairs in the permission relation do not create an exception.

### 5.2 Exhaustion yields an exact deficient set

Suppose expansion from unassigned root $r_0$ has closed without a free token. Let $I$ be the reached requests and $J$ the reached tokens.

First, $J=N_A(I)$. Every reached token was reached from a permitted request, giving $J\subseteq N_A(I)$. For the reverse inclusion, consider a permitted token of a reached request. If the pair is unselected, its forward arrow was examined when that request was expanded. If the pair is selected, the request is not the root and was reached along the ownership arrow from that same token, so the token was already reached. Thus no permitted token has been omitted.

Second, current ownership is a bijection

\[
J\longleftrightarrow I\setminus\{r_0\}.
\tag{9}
\]

Every token in $J$ is occupied, and its owner is reached. Owners are distinct because $\mu$ is injective. Every reached request except the root was reached as such an owner. The root is unassigned and is not one of them.

Consequently

\[
|N_A(I)|=|J|=|I|-1,
\tag{10}
\]

contradicting (1). The reader can inspect the actual native labels in this set; no count of unrelated local witnesses is used.

### 5.3 Termination and universality

Expansion marks a finite number of labels and expands each reached request once. It therefore either reaches a free token or closes. Under (1), closure without a free token is impossible by (10), so every incomplete permitted partial assignment can be repaired to assign one more request.

Starting from the empty function and repeating this extension at most $|R|$ times gives a total permitted injection. This proves (2) and its arbitrary finite extension. It does not assume that the neighborhood sets are disjoint, connected, different from one another, or related to the illustrated input by continuous variation.

Conversely, a total permitted injection implies (1): for every $I$, its distinct images $f(I)$ are a subset of $N_A(I)$, giving $|I|=|f(I)|\le|N_A(I)|$. Thus the construction supplies a witness when one exists and a native deficient-set obstruction otherwise.

### Boundaries

If $R$ is empty, the empty function is the answer and no expansion is required. If $T$ is empty and $R$ is nonempty, any root immediately gives $J=\varnothing$, violating (1) on a singleton. A duplicate row is allowed; the law counts distinct request labels even when their permitted sets are equal. Unused tokens are harmless when enough permitted tokens exist. A token outside a closed region cannot repair it without a permitted incidence from a reached request. Disconnected incidence classes need no extra case: expansion examines the class reachable from the chosen root, and (1) applies to its reached requests.

## 6. The same illustrated input under a weaker hypothesis

Retain the entire table $A_0$ but weaken (1) to

\[
H_2(A):\quad\forall I\subseteq R\text{ with }|I|\le2,
\quad |N_A(I)|\ge|I|.
\tag{11}
\]

The illustrated table and all its native observations are unchanged. It still has a full assignment. The universal target over the new class is false.

The supplied table $B$ has rows

\[
a:\{0,1\},\quad b:\{0,1\},\quad
c:\{0,1\},\quad d:\{2,3\}.
\]

Every one- or two-request subset can be assigned distinct tokens. Nevertheless $I=\{a,b,c\}$ has $N_B(I)=\{0,1\}$, so no total injection exists.

The figure exposes the first broken warrant. Start with $\mu(a)=0,\mu(b)=1$ and root $c$. Every route remains among requests $a,b,c$ and tokens $0,1$. The outside free tokens $2,3$ have no permission from those requests. The closed region has three requests and two tokens. The original law excludes it; (11) says nothing about that three-request set.

This is a change in the legal class, not a modification of $A_0$. A successful drawing of $A_0$ alone would not communicate which scope is intended.

## 7. Exact observation obstructions and repairs

![Identical coarse observations, different simultaneous assignments and dependency requirements](Q182-04-controls-figure.png)

### 7.1 Marginal counts do not recognize the stronger scope

Both $A_0$ and $B$ have ordered row sums $(2,2,2,2)$, ordered column sums $(3,3,1,1)$, and a successful assignment on every subset of at most two requests. Thus the proposed marginal observation identifies these tables. One has a full assignment and the other does not.

This pair refutes inference from that observation over the $H_2$ class, or its use to recognize $H$ from a raw table. It does not refute a constant yes verdict under an already trusted promise of $H$, because $B$ is then excluded.

### 7.2 Pairwise intersection cardinalities are still insufficient

The supplied $C,D$ have rows

| Request | $C$ | $D$ |
|---|---|---|
| $a$ | $\{0,1\}$ | $\{0,1\}$ |
| $b$ | $\{0,2\}$ | $\{0,2\}$ |
| $c$ | $\{0,3\}$ | $\{1,2\}$ |
| $d$ | $\{0,1\}$ | $\{0,1\}$ |

Both have four tokens, four row sizes equal to two, intersection size two for the labelled pair $(a,d)$, and intersection size one for every other distinct labelled request pair. In $C$, $(f(a),f(b),f(c),f(d))=(0,2,3,1)$ works. In $D$, all four rows permit only tokens $0,1,2$, so no injection exists. Pairwise cardinalities lose which token identities realize the overlaps.

### 7.3 Even a trusted legality promise does not make the coarse view a witness decoder

Derive $F$ by exchanging rows $c,d$ of $A_0$:

\[
F:\quad a:\{0,1\},\quad b:\{0,1\},\quad
c:\{1,3\},\quad d:\{0,2\}.
\]

Both $A_0$ and $F$ satisfy $H$. They have identical observations under both proposals, even when those observations are combined. However, $A_0$ forces $f(c)=2,f(d)=3$, while $F$ forces $f(c)=3,f(d)=2$. To see this, requests $a,b$ already require both tokens $0,1$ in any injection. Their complete witness sets are therefore disjoint.

In general, if $W(A)$ is the set of acceptable native witnesses and $O(A)$ the supplied view, a decoder depending only on that view exists exactly when

\[
\forall v\in O(\mathcal C),\qquad
\bigcap_{A\in\mathcal C:\,O(A)=v}W(A)\ne\varnothing.
\tag{12}
\]

A decoder must choose one value valid for every table in the view fibre; conversely, selecting such a value for each finite fibre defines a decoder. Here the named requests and tokens provide common native witness handles. The $A_0,F$ fibre violates (12) even within the legal class.

The missing distinction is permitted-incidence identity. The complete tables already supply it. The repaired drawing restores one labelled token endpoint for all references to that token and one permission connection per positive table entry. In the restricted two-table comparison $A_0,F$, the single probe $A(c,2)$ distinguishes the inputs; no claim is made that this one probe solves the whole source class. The general construction obtains the needed incidences as it expands reached rows.

## 8. Change the dependencies: irreversible arrival-order choices

The original conclusion permits every final value to depend on the complete table. The control instead asks for functions

\[
g_a(A_a),\quad g_b(A_a,A_b),\quad
g_c(A_a,A_b,A_c),\quad g_d(A_a,A_b,A_c,A_d),
\]

whose outputs are irrevocable and form a permitted injection for every completed table satisfying $H$.

This strategy does not exist. In both supplied inputs $E_0,E_1$, the first row is $a:\{0,1\}$. In $E_0$, the later rows are $b:\{0\},c:\{2\},d:\{3\}$, forcing $g_a=1$. In $E_1$, they are $b:\{1\},c:\{2\},d:\{3\}$, forcing $g_a=0$. Both inputs satisfy $H$. One function of the identical first row cannot meet both requirements.

The figure locates the failed operation, rather than blaming existence of an assignment: the route reversal changes an earlier request's selected token, and that operation is forbidden by irrevocability. Every completed table still has a simultaneous assignment.

If previous assignments may be revised, the construction works while rows arrive. Every prefix inherits the all-subset law from the completed legal table. The reader can extend the current prefix assignment using the same local route; final values are committed only after the full input is available. This is a repaired dependency contract, not a proof of the original irrevocable one.

## 9. Reader contract and information costs

The legend teaches these exact facts:

* A circle denotes one native request label; a rounded square denotes one native token label.
* Positive table entries, and only those entries, give permitted incidences.
* A reverse arrow denotes the unique currently selected owner; a forward arrow denotes a permitted unselected pair.
* A free token has no current owner. A route changes one partial assignment as in (8), not several independent row choices.
* A closed region is certified only after every outgoing option of every reached request has been examined. Selected pairs omitted from forward arrows have their tokens already reached through the corresponding owner step.
* The class premise applies to every request set, including the set generated by this particular exploration.

The construction uses finite traversal and exact label equality. It does not require the reader to know a maximum-matching theorem. The local route exchange and closed-region pairing are the displayed proof steps; their correctness is established in Section 5. A theorem caption alone would not provide the operation used to obtain (7).

Orbit-style packing is not selected here because the native neighborhoods are not disjoint. Their overlap is retained as incidence. The eventual deficient-set count is justified by a newly constructed ownership bijection and complete reachability closure. Those are the relationships the reader must inspect.

The reader may disregard node position, edge length, angle, label ordering, which free token is found first and which successful simple route is chosen. They may not disregard token identity, arrow role, an unexplored permission, a repeated request binding, or permission to revise earlier assignments.

## 10. Comparison under the same native access

The underlying native criterion is Hall's distinct-representative condition. Its historical theorem is not new here: Hall's 1935 paper treats arbitrary overlapping subsets and proves the union-size criterion. The present report gives its own complete constructive argument above. [Hall, *On Representatives of Subsets*, Theorem 1](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf).

### Direct symbolic proof

A symbolic proof can define residual reachability, reverse an alternating route, and use $N_A(I)=J$ and $|J|=|I|-1$. It needs the same native identities and the same complete exploration. Written compactly, it can be shorter than the drawing and its teaching material. No superiority in proof length or cognition is claimed.

The picture makes the same proof operational: the reader follows the permission/owner distinction and obtains the actual function. That witness extraction, rather than a different truth value, is the intended gain over a captioned specimen.

### Strong prepared graphical calculus

The prepared competitor is the standard bipartite matching or unit-capacity flow drawing with alternating routes and deficient cuts. It is given the same complete Boolean table, hypothesis, and ability to revise provisional choices. It can match this construction exactly. Hopcroft and Karp explicitly translate a Boolean array to a bipartite graph and illustrate selection reversal along an augmenting path; their Figure 1 and Lemma 1 provide a direct graphical comparison. [Hopcroft and Karp, *An $n^{5/2}$ Algorithm for Maximum Matchings in Bipartite Graphs*, Sections 1–3](https://web.eecs.umich.edu/~pettie/matching/Hopcroft-Karp-bipartite-matching.pdf).

The design result is not a new calculus. It is the derivation of why this calculus is appropriate: unique ownership turns conflicting choices into directed dependencies; exhaustion creates an exact closed region; the native all-subset law excludes that region. None of those proof operations or the graph was supplied as the source's arrangement.

A general factor graph can also retain the permission factors and all-different constraint. Eliminating that high-arity constraint through separate marginals would lose the coupling; exact inference must retain it or derive an equivalent matching construction. Factor graphs are an established calculus for representing factor-variable incidence, not a guarantee that arbitrary cyclic local calculations suffice. [Kschischang, Frey and Loeliger, *Factor Graphs and the Sum-Product Algorithm*, Sections II and VI](https://www.isiweb.ee.ethz.ch/papers/arch/aloe-2001-1.pdf).

### Costs separated

| Work | What is required |
|---|---|
| Identify the proof principle | Derive the partial-injection invariant, unique-owner dependency, reversible route and closed-region contradiction. Recognizing the established matching theorem can shorten discovery; it must not be credited to visual perception. |
| Construct the picture | Read table entries and the current assignment; create one request mark, one token mark and one connection per permitted pair; determine each direction locally. |
| Read a successful extension | Expose reachable local alternatives, trace one simple route, and change its selected pairs. A discovered route is sufficient; all unused alternatives need not be explored after success. |
| Read failure | Exhaust every reachable continuation, verify closure, and inspect the actual ownership pairing and unassigned root. A sampled failed route is insufficient. |
| Validate the class premise | Either receive $H$ as a trusted native hypothesis or verify it. Literal subset checking has $2^p$ subsets for $p$ requests. The complete construction instead produces a total injection or an explicit deficient set, which independently settles this criterion. |
| Teach the convention | Explain the two node sorts, native label identity, permission/ownership directions, provisional assignments, and closure. |

With $p=|R|$, $q=|T|$ and $m$ positive table entries, constructing adjacency lists costs $O(pq)$ from a dense table. Using those lists, one complete expansion costs $O(p+q+m)$; at most $p$ successful expansions give $O(p(p+q+m))$ work after construction. The supplied Python solver scans matrix rows directly, so its bound is instead $O(pq+p+q)$ per expansion and $O(p(pq+p+q))$ overall. Its separate exhaustive audit and class-census routines deliberately do more work and are not included in either solver bound. The drawing uses $p+q$ native-label marks and $m$ connections. These are operation and mark counts, not empirical reading-time estimates. A large graph may require indexed views; a failure certificate must still account for all outgoing permissions of its reached requests.

This simple procedure is not a fastest matching algorithm. Hopcroft–Karp batches shortest augmenting routes and has the classical $O((m+p+q)\sqrt{p+q})$ bound. That prepared method remains available under the same input access; no algorithmic-speed advantage is asserted here.

## 11. Relation to the earlier project results

Round 03 earns a complete packing certificate after deriving disjoint cycle types. The new construction does not assume an analogous decomposition. It starts with overlapping permissions and discovers the repair and failure relations needed to preserve one simultaneous assignment.

[Q148](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/archive/docs/research/addressed/Q148.md) records compatible-witness transfer under supplied translation policies and proof forms. [Q179](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/archive/docs/research/addressed/Q179.md) derives possible joint observations but leaves depiction and arrangement to the designer. Here native ownership derives the arrow directions, the route rewrite and the closed boundary. The weaker observation controls test that choice directly.

The scope of the general procedure is exact finite semantics with explicit dependencies. A useful short physical certificate is demonstrated for this independent brief, not promised for all mathematics. The matching extension to arbitrary finite sizes is established by the uniform termination and invariant proof, not by the finite audit.

## 12. Deliverables, verification and completed requirements

The package separates raw native inputs, independent expectations, construction output and the reader artifact. The renderer's local graph conversion does not consult the independent expectations or a precomputed full solution. The reader starts from actual permissions and one provisional assignment.

The executable implements the exact `q182-04-independent-native-v1` table-and-injection contract. It is not a parser for arbitrary mathematical prose or an implementation of automatic short-figure discovery for all inputs accepted by the general finite procedure.

The independent audit exhausts all $65{,}536$ Boolean $4\times4$ tables and enumerates all $24$ token permutations for each. It finds $37{,}823$ tables satisfying $H$, $45{,}729$ satisfying $H_2$, and $7{,}906$ satisfying $H_2$ without a full assignment. These counts audit the finite source; they are not the proof of universal coverage. The implementation's verification results, including route and closure checks, are recorded separately in `checks.json`; rendered and interactive checks are in `Q182-04-reader-checks.json`.

The native engine independently compares the all-subset predicate, exhaustive native witnesses and the constructed answer on all $65{,}536$ tables. It also checks every valid partial assignment on every rectangular table with both dimensions at most three: $689$ tables, $6{,}330$ partial assignments and $9{,}584$ rooted searches. These give $7{,}689$ verified route reversals and $1{,}895$ exact deficient sets. The eight main tables add $269$ partial assignments and $517$ rooted searches. Exact residual-to-native decoding passes $72{,}135$ round trips. Altered schema meanings and invalid tables, assignments, routes and residual records are rejected.

The separate JavaScript reader audit passes $130{,}702$ assertions, including all $512$ Boolean $3\times3$ tables, $5{,}504$ valid partial assignments and $8{,}448$ rooted searches. It checks native incidence readback from SVG, physical matrix alignment, actual arrow endpoints and directions, route reversal, closure, and the interactive controls. Both PNG figures were visually inspected. No real-browser layout audit or human comprehension study is claimed.

Reproduce from the unpacked package directory:

```sh
python3 q182_independent_audit.py
python3 q182_matching.py --self-test
python3 q182_matching.py --compile Q182-04-independent-inputs.json
node Q182-04-build-figures.cjs
node Q182-04-reader-checks.cjs
```

The full code, native inputs, generated JSON, reader, vector and raster figures, independent audit, and reproduction instructions are included. No human comprehension study or empirical salience claim is made.

| Request04 obligation | Resolution |
|---|---|
| Procedure before the independent claim and geometry | Frozen native strategy procedure and provenance, Section 1 |
| Quantifiers and permitted dependencies | One simultaneous function of the whole table, Section 2; restricted strategy, Section 8 |
| No supplied proof decomposition | Overlapping permission rows retained; dependencies derived from injectivity, Section 3 |
| Discover the decisive visual relationship | Unique owner generates repair routes; full exploration generates a closed region, Section 3 |
| Obtain a witness on a fresh input | Locally construct (6) and decode (7), Section 4 |
| Cover arbitrary legal inputs | Route preservation, exact closure, contradiction and finite iteration, Section 5 |
| Change scope with specimen fixed | $A_0$ unchanged under $H$ and $H_2$; $B$ identifies the broken three-request warrant, Section 6 |
| Refute marginal and pairwise readings | $A_0/B$ and $C/D$, Section 7 |
| Refute witness extraction even with legality promised | Legal $A_0/F$ fibre has disjoint witness sets, Section 7.3 |
| Derive and supply missing information | Preserve actual permission incidence and native token identity, Section 7.3 |
| Test dependence and repair the reading | $E_0/E_1$ refute irrevocable online selection; revision permits the construction, Section 8 |
| Charge legend, discovery, construction and reading | Sections 9–10 |
| Compare direct proof and strongest prepared graphics | Matching/flow calculus receives identical access and can match the result, Section 10 |
| Boundaries and independent checking | Empty sets, duplicate rows, unused tokens, arbitrary partial assignments and complete finite audit |

Every asserted matching result has a complete proof and a native witness or obstruction decoder. The general finite fallback and the limits of automatic short-figure discovery are stated separately; neither is used to replace the independent visual construction.
