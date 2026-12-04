# Q148 resolved: representative graph panels with compatible native witnesses

## Result and scope

For the entire input class specified in Q148, there is a terminating producer
of finite assembly rules. The class is: finite directed graphs with named edge
labels; arbitrary finite directed walks; a finite conjunction of regular-path
premise atoms; designated public variables; and a finite disjunction of finite
conjunctions of regular-path conclusion atoms. Variables may overlap without
restriction. Every repetition in every regular expression is independent.
The conclusion has no negation, disequality, simple-path condition, or requirement
that distinct atoms use distinct edges.

The producer returns either:

1. **VALID:** a finite table of graph-assembly rules, an initial panel, and a
   locally checkable certificate that every completed legal expansion has a
   joint conclusion witness; or
2. **FALSE:** a finite graph, an actual premise match, and failure of every
   conclusion branch, checked by an independent finite-graph search.

An optional implementation budget returns **UNKNOWN**, carrying neither claim.
The unbounded mathematical procedure terminates. A valid claim can still lack
a finite catalogue of *concrete* representatives; §8 proves this for the identity
claim on nonempty directed paths. A finite rule for assembling panels succeeds
there.

This answer gives a construction, not a new claim of decidability of regular-query
containment. The relation to that established problem is stated in §10. The new
lemmas and resource separations used here are proved below, with executable
producers, checkers, native readers, and independent finite tests accompanying
the proof.

## 1. Exact semantics

Fix the finite alphabet consisting of labels mentioned in the input. Other
recipient labels cannot be used by any input expression and need not be searched.
A native graph has vertices and directed labelled edges. Edge identifiers in
the executable designate actual edge records. Several records may have the same
source, label and target; neither the proof nor the lower bounds require such
duplicates. In a relational graph, they can be identified.

An atom `R(s,t)` is witnessed by a vertex assignment to `s,t` and a finite directed
walk whose label word belongs to the language of `R`. An empty walk has equal
endpoints and is permitted exactly when `R` accepts the empty word. Distinct
variable names do not assert distinct assigned vertices. A repeated variable
name in one branch denotes one assignment used by all its atoms.

Only public names are fixed between premise and conclusion. Every other variable
in a conclusion branch is existentially bound in that branch, even if its spelling
also appears privately in the premise. Branches have independent existential
scopes. Empty conjunctions and empty disjunctions mean true and false,
respectively. Empty finite graphs are allowed. In particular, an empty premise
with no assigned public vertices does not imply the existence of a vertex.

The claim is

\[
\forall G\text{ finite}\;\forall m\in\operatorname{Match}(P,G)\;
\exists j\;\exists n\in\operatorname{Match}(Q_j,G):
 n|_{\mathrm{public}}=m|_{\mathrm{public}}.
\tag{1}
\]

The universal quantifier covers the supplied walks, not just the public vertex
tuple. Positive conclusions depend only on the existence of appropriate walks,
so this has the same validity condition as ordinary query containment. The reader,
however, receives and uses the particular supplied walks.

## 2. Deriving the representative expansions

### 2.1 A fixed finite edge pattern

For a finite pattern made of single-edge atoms, make one vertex for each variable
and one labelled edge for each distinct required source-label-target triple.
Call this graph `F`. In relational graph semantics, a satisfying vertex assignment
is exactly a label-preserving homomorphism `h:F→G`. For native readback, select
one realizing native edge record for each required triple; the supplied premise
match provides such a choice.

If duplicate premise atoms deliberately choose different parallel edge records,
the deduplicated `F` does not reproduce both recorded choices with one edge map.
To factor that entire record-level match, retain one canonical edge record per
atom instead. This changes no positive validity result. The regular-path
construction in §2.2 retains one edge per supplied walk position, so its coverage
map does reproduce every selected record, including repeated native edges.

Suppose a conclusion branch has vertex assignment `ν` and walks `w_a` in `F`.
Its transported witness is

\[
\nu'=h\circ\nu,\qquad w'_a=h(w_a).
\]

Every adjacent pair of edges remains incident, every label word is unchanged,
and every repeated endpoint variable receives the same image. This remains true
when `h` identifies two previously distinct vertices or edges. No injectivity
is required.

### 2.2 Regular-path expansions, including empty walks

For each premise atom `R_i(s_i,t_i)`, select a word `w_i∈L(R_i)`. Replace it by a
directed path labelled by `w_i`, using fresh internal vertices. The named endpoints
are the corresponding premise-variable vertices. For `w_i=ε`, identify
`s_i=t_i`; take the equivalence relation generated by all these identifications.
Call the resulting finite graph `E(w_1,…,w_m)`.

It has its canonical premise match. No equality of two nonempty words' internal
vertices is imposed merely because a future recipient may identify them.

**Coverage lemma.** Every native premise match factors through one such expansion.

**Proof.** Read the label word of each supplied premise walk. Map each named vertex
to its supplied assignment, and each internal path position to the vertex reached
at that position in its supplied walk. Map each expansion edge to that position's
actual native edge. Shared variable names give equal endpoint assignments. An
empty supplied walk has equal endpoints, so this map descends through all required
quotients. It is a label-preserving homomorphism `h_m:E(w)→G`. Repeated visits to
a native vertex or edge cause no problem. ∎

**Canonical-expansion criterion.** Claim (1) holds if and only if every legal
`E(w)` has a conclusion match preserving its public assignment.

**Proof.** Necessity uses the canonical premise match in the finite graph `E(w)`
itself. For sufficiency, obtain a conclusion match in `E(w)` and transport it by
`h_m` using §2.1. ∎

This is a coverage proof for a derivable family, not an enumeration of all finite
recipient graphs. The graph-formation operations in the next section generate
exactly these expansions.

## 3. Deriving a finite assembly rule

### 3.1 The canonical stream

Compile each premise expression to a finite deterministic word automaton. Process
the premise atoms in their input order; no decomposition is supplied. Initially
create the named premise/public vertices, and place a cursor at the first source.

For an input letter, introduce a fresh vertex, add an edge with that label from
the cursor, and move the cursor to the new vertex. At the end delimiter, allowed
only in an accepting premise-automaton state, identify the cursor with that atom's
named target. Then put the cursor at the next atom's source. An empty word therefore
identifies its named source and target. A completed stream is precisely a word
tuple in the product of the premise languages.

The temporary vertex created for a nonempty word's last edge becomes its target
at the delimiter. This convention makes the empty-word rule uniform. It is
isomorphic to §2.2's expansion after the delimiters have been processed.

These operations derive the native graphical vocabulary: named vertices,
labelled edges, the current path endpoint, and justified endpoint identifications.
The additional marks below are derived from the conclusion variables and regular
expressions.

### 3.2 A partial witness profile

Consider one conclusion branch with `e` nonpublic variables. Its nondeterministic
reader may assign any subset of its as-yet unassigned variables to a newly
introduced vertex. At initialization, each such variable may independently
choose any named premise vertex, or remain unassigned. Multiple variables may
choose the same vertex. A chosen variable stays assigned.

Retain these graph vertices:

- every named premise/public vertex;
- the current cursor vertex;
- every vertex selected for an existential conclusion variable.

Retain the exact equality partition of their names. For example, the cursor,
a premise endpoint, and two conclusion variables can all denote one vertex.
Let `B` be this set of retained vertices.

For each distinct conclusion expression choose an epsilon-free finite automaton
`A`, with state set `S_A`, initial state `s_A`, and accepting set `F_A`. Epsilon
elimination adjusts transitions and accepting states; it does not prohibit empty
walks. Retain the relation

\[
\rho_A\subseteq(B\times S_A)\times(B\times S_A)
\]

defined by

\[
((v,p),(w,q))\in\rho_A
\iff
\text{there is a walk in the processed graph taking automaton state }p
\text{ to }q\text{ from }v\text{ to }w.
\tag{2}
\]

The empty product walk is included. This is a finite binary relation with a direct
meaning in native walks. It is not a Boolean verdict about the entire claim.
One profile consists of the partial *joint* variable assignment, its equality
partition, and all these relations.

### 3.3 Local rules and their correctness

**Introduce and select.** Add an isolated vertex. Initialize its product-state
diagonal. Branch over all subsets of unassigned conclusion variables that may
choose it. This is finite because the input has finitely many variables.

**Add an edge.** For native edge `v —a→ w`, add product edges

\[
(v,p)\longrightarrow(w,q)\quad\text{for every }q\in\delta_A(p,a),
\]

and take transitive closure with the existing relation. Every newly available
product walk is a concatenation of old walks and new product edges, and every
such concatenation is available. Thus (2) remains exact.

**Identify endpoints.** Apply the justified native vertex quotient to the
equality partition and to both endpoints of every pair in `ρ_A`; then take
transitive closure again. Reclosure is necessary: identifying two endpoints can
enable a concatenation that was impossible before the quotient. The generated
relation is exact because a walk in the quotient is a concatenation of old walks
whose endpoints become equal.

**Forget.** When a vertex has no premise name, no conclusion-variable name and
no cursor name, delete it from the retained set and restrict each already-closed
`ρ_A` to the remaining product vertices. All walks through the forgotten vertex
are still recorded. Every future edge and endpoint quotient refers only to a
named premise vertex or the cursor; it cannot directly refer to a forgotten
vertex. Therefore forgetting loses no fact needed by a continuation.

The active graph has at most `p+e+1` vertices after a letter step, where `p` is
the number of named premise/public vertices. During that step, before an old
unselected cursor is forgotten, at most `p+e+2` are required.

**Terminal test.** Require that every existential variable has been assigned.
For each conclusion atom `R(s,t)`, require

\[
((\nu(s),s_A),(\nu(t),q))\in\rho_A
\quad\text{for some }q\in F_A.
\tag{3}
\]

All tests use the same `ν`. Conjunction imposes no further restrictions on how
the chosen walks may intersect. Conditions (2)–(3) are consequently equivalent
to a conclusion match for that branch.

### 3.4 Completeness of the choices

Take any conclusion match in a completed expansion. Assign each of its
existential variables when its selected vertex is introduced. If the vertex is
a final quotient class of named endpoints, choose an initial named representative.
Assign several variables at once if they need that same vertex. Thus one permitted
nondeterministic history realizes the entire final assignment. Exactness of (2)
then makes all terminal tests succeed.

Conversely, a successful history assigns actual vertices and each terminal
relation entry gives a walk satisfying its atom. It therefore gives a match.
This proves exactness, including later endpoint quotients and empty walks.

### 3.5 Determinization and termination

For each branch, retain the *set* of all attainable profiles. Equal profiles can
be merged because their retained identities and relations give exactly the same
possibilities under every future local operation. Do not merge different atom
assignments independently. Keep the whole profile.

Combine these sets with the premise generator's finite state. Explore every
reachable deterministic state, with every legal next label and delimiter.

If a completed state has no accepting profile in any branch, its stored input
trace gives the finite counterexample `E(w)`. Otherwise complete exploration
gives a finite table closed under every legal continuation. Every terminal state
in that table has a joint witness, so coverage and transport prove (1).

Here is an explicit finite bound. For branch `j`, let

\[
h_j=p+e_j+1,\qquad T_j=\sum_A |S_A|^2.
\]

There are at most

\[
A_j=2^{e_j}h_j^{h_j}\,2^{h_j^2T_j}
\tag{4}
\]

profiles: choose unset variables; partition the remaining named handles; choose
each product relation. This deliberately overcounts impossible combinations.
The cursor's presence is determined by the generator stage. With
`g = 1 + Σ_i |D_i|` premise-generator states, a sufficient deterministic-state
bound is

\[
M=g\,2^{\sum_j A_j}.
\tag{5}
\]

The endpoint width is linear in the number of named variables; the relation
annotation is at most `h_j² T_j` bits per profile; the full set can be exponentially
larger. Thompson automata followed by epsilon elimination have linearly many
states in expression syntax size. The executable uses a minimized DFA when it
is smaller, otherwise the NFA, so this state-size bound remains available.
The premise DFAs have at most exponentially many states. Equations (4)–(5)
therefore give a doubly exponential bound in the total input size, with an
unspecified polynomial in the exponent.

The explicit producer is not claimed to attain the optimal containment decision
space bound. It stores its proof table. Time is bounded by at most `M` states
times at most `|alphabet|+1` transitions, times all current profiles, all subsets
of unset variables, and finite product-relation closure. This is an effective
bound on preparation, not a practical small-input promise.

## 4. What must be retained at a join

Consider a graph assembled as `H ∪_B K`, where the vertex intersection is exactly
the named boundary `B`; edges may belong to either side. Summarize each side by
the profiles of §3, retaining `B` and selected conclusion vertices.

Combine two profiles only when their *joint* partial assignments are compatible:

- a variable assigned on both sides must denote the same vertex in `B`;
- a variable assigned in `H \ B` cannot simultaneously be assigned in `K \ B`;
- a variable selected privately on one side is left unassigned on the other;
- assignments of different variable names may coincide whenever their native
  vertices coincide.

In particular, independently selecting two private vertices for the same
variable does not authorize identifying those vertices. That would change the
native graph and invent a witness.

Embed both product relations into the union of their retained vertices. The
joined relation is

\[
\rho_A^{H\cup_BK}=\operatorname{TC}
 (\rho_A^H\cup\rho_A^K),
\tag{6}
\]

with identity pairs included. To prove (6), split any product walk when it moves
between sides; each such transfer happens at a boundary vertex. Each segment
belongs to one retained relation. Conversely concatenate the recorded segments.
The remaining issue is precisely compatibility of assignments, which the first
test enforces.

The serial compiler derives a particular decomposition directly from the premise
atom list. Its already selected variables stay pinned through the join, so it
enforces these conditions without being given an alignment. Equation (6) also
explains how to use a branching decomposition if one is later chosen.

## 5. Native reading, substitution, and costs

### 5.1 Reader

Given a fresh premise match, perform these steps.

1. Check the supplied vertex names, edge incidence, endpoint equality and each
   word's premise-language acceptance. If the premise match is trusted, this
   validation may be omitted; the executable performs it.
2. Build the canonical expansion of its words. Record the map from every
   expansion edge to the actual supplied edge identifier, and from every
   expansion vertex to its native vertex.
3. Replay the finite profile transitions. Attach one whole concrete variable
   assignment to each surviving abstract profile. If profiles coincide, keep
   one whole record. Their future possibilities agree by §3, so this remains
   complete. Never choose the assignments of different atoms independently.
4. Select a terminal branch/profile satisfying (3). For each atom, run a
   breadth-first search in that atom's automaton product with the *stored
   expansion*, using the selected endpoint assignment. This recovers actual
   expansion-edge sequences.
5. Map those sequences and all assigned vertices through the recorded native
   map. Return the branch, the assignment, and the complete native walks.

Step 4 is an explicitly charged reconstruction search. It is not a search of
unrevealed recipient adjacency. One can instead maintain edge-concatenation
provenance during the local rules; the delivered implementation uses the simpler
charged reconstruction.

### 5.2 Substitution theorem

If `h:G→G'` preserves labels and edge incidence, map every supplied vertex and
edge by `h`. Its words and canonical expansion do not change. The chosen canonical
branch and witness can therefore be mapped to `G'` by `h∘h_m`.

For the delivered deterministic reader, all choices and all BFS searches are made
on the canonical expansion, not by ordering native identifiers. Thus, for a fixed
input specification, transporting the supplied match and then reading yields
the transported readback. Identifying native vertices is allowed. Any equality
required by repeated variables or repeated path endpoints is preserved by function
composition.

A bijective renaming of variable names, labels, vertex IDs or edge IDs gives an
equivalent problem after renaming the expressions and records consistently.
Reordering premise atoms also preserves validity, although it can change the
size of the compiler's intermediate table. The examples check this explicitly.

### 5.3 Separate resource accounts

Let `N` be the sum of the supplied premise-walk lengths, `n≤p+N` the number of
expansion vertices, `B` the largest number of retained profiles during reading,
`e=max_j e_j` (zero if there are no branches), and `O` the total number of returned
native edges, counting repetitions across conclusion walks.

| Resource | Bound or charged work |
|---|---|
| Preparation | Regex compilation, reachable-state saturation bounded by (4)–(5), certificate construction and separate certificate checking. |
| Semantic working information | At most `B` profiles; each stores finite equality/selection information and product-relation bits. For fixed input this is independent of `N`. |
| Native provenance | One concrete assignment per retained profile, at most `O(B e log(n+1))` bits for expansion indices; plus the materialized expansion and edge-reference map, `O(N+p)` records. Native identifier bit lengths must also be counted. |
| Supplied-input inspection | `N` walk-edge lookups for validation, plus one pass over the provided edge/vertex inventory to index it. If a full recipient graph is provided, its full inventory is charged. The reader needs only the supplied-walk edge records and assigned vertices. |
| Stored-input work | Expansion construction, one replay of the `N` labels, and per-atom product BFS. These are additional passes over stored information, reported separately. |
| Product BFS | For automaton `A`, at most `n|S_A|` reached product vertices, with transition work charged for the stored expansion edges and NFA transitions examined. |
| Output | `O` native edge references plus branch and vertex assignment. A BFS witness for an atom has length less than `n|S_A|` when nonempty, hence `O≤nΣ_atoms |S_A|` is a safe bound. |
| Unrevealed recipient search | None. If a different implementation searches recipient adjacency, its searches must be added. |

The finite semantic summary does not store arbitrarily long output edge sequences
for free. The implementation buffers the expansion and reports stored reconstruction
work. The lower bound below separately fixes a no-reread access model.

## 6. Required last-edge control and changed premise

From

\[
(ab)^+(x,u)\land(cb)^+(x,u)\land d^+(u,y)
\]

with only `x,y` public, derive

\[
\exists p,q,j\quad
(ab)^*a(x,p)\land b(p,j)\land
(cb)^*c(x,q)\land b(q,j)\land d^+(j,y).
\tag{7}
\]

Read each incoming sequence's last edge. If its word is `(ab)^m`, its prefix
through the penultimate edge has word `(ab)^(m−1)a`; if the other is `(cb)^n`,
its prefix has word `(cb)^(n−1)c`. Set `p,q` to the sources of the removed edges,
and set `j` to the premise assignment to `u`. Both removed edges are actual `b`
edges with that target. Retain the whole supplied outgoing `d+` sequence.

Thus the answer preserves both required prefixes. It does not just point to two
last edges. On an already validated random-access sequence, locating each last
edge takes constant accesses. Validating or traversing forward-only sequences
costs their lengths; returning every prefix edge costs the output length, or an
additional charged rescan if it was not retained.

Now change the premise to

\[
(ab)^+(x,u)\land(cb)^+(x,v)\land d^+(u,y)\land d^+(v,y).
\]

Take six distinct vertices `x,p,q,u,v,y`, with exactly these edges:

\[
x\xrightarrow a p\xrightarrow b u\xrightarrow d y,
\qquad
x\xrightarrow c q\xrightarrow b v\xrightarrow d y.
\]

The premise holds. The only incoming `(ab)+` path ends at `u`, and the only
incoming `(cb)+` path ends at `v`. There is no other route and `u≠v` in this
particular graph, so (7) fails. Both local last-edge operations still work.
`examples/changed.certificate.json` is the producer's independently checked
six-vertex, six-edge counterexample.

## 7. Why atom-by-atom panel synthesis is unsound

For each `k≥0`, use public `x,y`, private `l,r,u_1,…,u_k`, and the premise

\[
\begin{aligned}
x&\xrightarrow{e^*a}l,&l&\xrightarrow{df^*}y,\\
x&\xrightarrow{e^*c}r,&r&\xrightarrow{bf^*}y,\\
x&\xrightarrow{e^*(a|c)}u_i,&u_i&\xrightarrow{(b|d)f^*}y
&& (1\le i\le k).
\end{aligned}
\]

The proposed conclusion is

\[
\exists z\quad x\xrightarrow{e^*a}z\land z\xrightarrow{bf^*}y.
\tag{8}
\]

Each atom alone is universally guaranteed: use `l` for the first, `r` for the
second. Those two choices do not satisfy the same assignment to `z`.

In a canonical expansion, let `S` be the indices whose left final label is `a`,
and `T` the indices whose right initial label is `b`. All repetition lengths
remain independent. The first atom's candidate vertices are exactly
`{l}∪{u_i:i∈S}`; the second's are exactly `{r}∪{u_i:i∈T}`. Hence (8) holds
exactly when `S∩T` is nonempty. Taking `S=T=∅` gives a finite counterexample
for every `k`.

If the reader receives the left piece, retains a summary, and then receives
the right piece without rereading the left, exact evaluation needs `2^k`
distinguishable semantic summaries. For unequal `S,S'`, choose an index in their
symmetric difference and attach the legal continuation `T={i}`. Exactly one
completion has a joint witness. A `k`-bit membership vector attains the bound
for this decision problem. Native edge output requires additional provenance.

This family has false universal claims. The next family proves the requested
lower bound even for claims that are all valid.

## 8. A valid claim forcing unbounded witness summaries

Fix `r≥1`, define

\[
L_r=(ac|ca)^r,\qquad
R_r=\bigcup_{j=0}^{r-1}(dd)^jbb(dd)^{r-1-j},\qquad
\Sigma=\{a,c,\#,b,d\}.
\]

The exponent denotes an explicit finite concatenation. These ordinary regular
expressions have total written size `O(r²)`. Let

\[
P_r(x,y): x\xrightarrow{L_r\#R_r}y
\]

and

\[
Q_r(x,y):\exists z\quad
x\xrightarrow{(a|c)^*a}z
\land z\xrightarrow{\Sigma^{2r}b(b|d)^*}y.
\tag{9}
\]

### 8.1 Validity and constructive witness

The right word has one selected pair `bb`, say pair `j`. The corresponding left
pair is `ac` or `ca` and has exactly one `a`, at index `i∈{2j+1,2j+2}`. Choose
the vertex reached immediately after the supplied walk's `i`th edge as `z`.
Return that prefix and the remaining suffix.

The first expression is satisfied. Before the matching right letter `t_i=b`,
the suffix has exactly

\[
(2r-i)+1+(i-1)=2r
\]

letters, and the remaining letters are all `b` or `d`. The second expression is
therefore satisfied. This construction uses the same actual `z` for both atoms
and works on every native graph, including walks that revisit vertices or edges.

For independently unbounded repetitions, substitute `e*t` for **every** letter
`t` in the premise and conclusion expressions, with a new label `e`. The premise
then has `4r+1` independently arbitrary padding lengths. The conclusion becomes

\[
x\xrightarrow{(e^*(a|c))^*e^*a}z,
\qquad
z\xrightarrow{(e^*\Sigma)^{2r}e^*b(e^*(b|d))^*}y.
\]

Count non-`e` labels and make the same cut immediately after the selected `a`.
No padding edge is discarded from the native prefix or suffix.

### 8.2 No-reread lower bound

Reveal the left subwalk first; retain a summary; then reveal the attached separator
and right subwalk. The first subwalk cannot be reread. An external record of it
that remains accessible, including an output record used as storage, counts as
retained information.

Restrict to legal zero-padding directed paths with fixed vertex IDs
`v_0,…,v_(4r+1)`. There is one edge `v_(i−1)→v_i` at each position. Each left
pair chooses one bit `β_j`, with `ac` for zero and `ca` for one. For the legal
right continuation selecting pair `j`, the **unique** possible shared endpoint is

\[
z(\beta,j)=
\begin{cases}
v_{2j+1},&\beta_j=0,\\
v_{2j+2},&\beta_j=1.
\end{cases}
\tag{10}
\]

Uniqueness follows because the first atom ends immediately after a left `a`,
while the second tests the right letter at the same index. Only the selected
pair has right letters `bb`, and the corresponding left pair has only one `a`.

If two unequal bit vectors gave the same summary, choose a differing coordinate
`j` and reveal the same continuation selecting `j`. A deterministic exact reader
would return the same vertex on both inputs, contradicting (10). Consequently

\[
\#\text{distinguishable summaries}\ge2^r,
\qquad\text{retained semantic information}\ge r\text{ bits}.
\tag{11}
\]

Retaining the bit vector attains this bound for selecting the endpoint index on
these fixed-ID, zero-padding paths. The conclusion's use of the same native `z`
forces the distinction; it is not a requirement to remember irrelevant labels.
Every universal implication in the family is valid.

For arbitrary native IDs and padding lengths, actual output additionally needs
endpoint handles and edge provenance. The delivered `read_indexing_walk` consumes
a one-shot edge stream, validates it, retains the earlier edge IDs, identifies
the selected endpoint, and returns both native walks. It reports `N` original
edge inspections, `N` retained edge references, `r` candidate endpoint records,
zero input rereads, zero recipient search, and `N` output edge references.

The lower bound is specific to the stated access model. With random access and
zero padding, after learning `j` a reader can inspect the selected left pair in
two additional edge accesses. Charge those rereads. With arbitrary padding and
no stored offsets, locating the pair can require a new traversal of the left.
No lower bound on a rescan algorithm is asserted by (11).

### 8.3 Validity versus finite concrete catalogues

The identity implication `a+(x,y) ⇒ a+(x,y)` is valid. Let `D_n` be the directed
simple path of length `n`, with public endpoints. An endpoint-preserving graph
homomorphism `D_l→D_n` must advance one vertex index for each edge, so `l=n`.
More generally, any concrete representative premise match has a fixed witnessing
walk length; its image between the endpoints of `D_n` must have length `n`.
No finite collection of concrete matches can therefore cover all `D_n`.

The finite extend-or-stop grammar and the copy-the-input-walk reader still prove
the claim. This separates an invalid implication, a valid implication without
the proposed concrete-catalogue form, and an unfinished search. In the positive
regular-path class, there is no additional valid-but-no-finite-assembly-rule
case: §3 proves that the finite rule always exists when the claim is valid.

## 9. Disequality, free identities, and the cycle control

### 9.1 What warrants a disequality

If a witness requires `v≠w`, transporting this particular witness through every
admissible map is justified precisely when every such map separates that pair.
Examples are a map injective on the pair, disjoint required sorts, or a source
law that rules out their identification in every legal target. A separately
checked image inequality supports a conditional reading, not an unconditional
universal inference.

Arbitrary label-preserving graph homomorphisms have no such separation property.
The two distinct vertices of the canonical pattern `a(x,y)` map to the single
vertex of an `a` loop. More generally, the one-vertex graph with a loop for each
input label admits a match of every satisfiable positive premise. Thus a satisfiable positive
premise cannot force a conclusion whose every branch requires a disequality.
This explains exactly why drawn separation cannot be retained as evidence.

For a free algebra on variables, an equation true of its generators transports
through every evaluation homomorphism. For a relatively free algebra, the same
argument works for its defining equational theory. Distinct terms can become
equal after evaluation or quotienting. The equality/disequality distinction is
the same as for the canonical graph.

### 9.2 Directed cycles

For `n≥1`, let `C_n` have vertices `Z/nZ` and directed edges `i→i+1`. An
orientation-preserving homomorphism `f:C_n→C_m` satisfies

\[
f(i)=c+i\pmod m.
\]

Closing the source cycle requires `n=0 mod m`; conversely the formula gives a
homomorphism whenever this holds. Therefore

\[
C_n\longrightarrow C_m\iff m\mid n.
\]

Given displayed lengths `n_1,…,n_t`, choose a prime divisor `p` of
`1+∏_i n_i`, taking the empty product to be one. Such a prime divides none of
the displayed lengths. The predicates

\[
T(n)=\mathrm{true},\qquad U_p(n)=(p\nmid n)
\]

are both preserved by specialization: a divisor of an integer not divisible by
`p` is also not divisible by `p`. They agree on every displayed cycle and differ
on the fresh cycle `C_p`.

This rules out inferring an arbitrary specialization-preserved predicate from
finitely many displayed truth values. It also rules out coverage of every cycle
by homomorphic images of a finite concrete cycle catalogue: every image length
divides one of the finitely many source lengths. It does not rule out a finite
parameterized proof or assembly rule. A finite directed chain of arbitrary
positive length followed by identification of its endpoints constructs every
cycle; a claimed invariant requires a separate proof for that rule. Finite
catalogue testing and such an inductive proof are different assertions.

## 10. Comparisons on the same inputs

| Method | What it supplies here | What still matters for Q148 |
|---|---|---|
| Canonical graph expansions | Exact coverage of native matches and the homomorphism test of §2. | There are infinitely many word tuples. The finite profile construction supplies a terminating quotient of their continuation behavior. |
| Regular-query containment | Decides exactly the universal implication (1). Canonical expansions and finite automata are established techniques. | A bare yes/no answer omits selected native vertices, actual edge sequences, and the compatibility explanation. The supplied table and reader expose them. |
| Automata minimization | Identifies states with the same accepted legal continuations. In the subset family, `2^k` distinctions are necessary and sufficient. | Acceptance equivalence alone need not retain witness provenance. In §8 every legal instance succeeds, while native readback still needs `2^r` witness-response distinctions. |
| Ordinary symbolic witness extraction | Can implement the same partial assignments, product relations, and reconstruction. | It ties the graphical reader in computation and information. The panels make the shared-variable choices and native routes inspectable. No asymptotic graphical advantage is claimed. |

Florescu, Levy and Suciu's original work proves the canonical-database criterion
and reduces containment to regular-language inclusion using finitely many joint
query mappings [1, Proposition 3.2 and Theorem 4.8]. Standard CRPQ containment is
EXPSPACE-complete [2, Theorem 4.1]. The explicit certificate table in this answer
can be doubly exponential, so it should not be confused with an optimal-space
decision implementation. The broader union-of-queries expansion formulation is
also stated in [3, Proposition 2.1].

The three project references address other input contracts. Candidate proof
auditing receives a proposed construction and claimed observation; Q145 receives
two native descriptions to compare naturally; Q141 begins with a source and
partial portfolio [4–6]. Here the representative family, its alignment data,
its finite summaries and its native reader are derived from the path-query claim.
The executable does not ask the user to supply these summaries.

## 11. Executable producer, checker, figures and unfamiliar input

All Python files use only the standard library. `README.md` gives the complete
JSON schema and commands. The main executable is `panels.py`:

- `produce` compiles the expressions, derives profiles, and saturates the finite
  state table; it returns `VALID`, `FALSE` or budget-limited `UNKNOWN`.
- `check` recomputes the initial state and every local transition, checks closure
  under every legal input token, and checks all terminal states. For `FALSE`, it
  independently enumerates joint vertex assignments and searches native graph
  products to reject every conclusion branch.
- `read` returns one branch, one compatible vertex assignment and actual native
  edge-ID sequences.
- `check-read` checks the supplied premise and every returned atom, including
  public assignment and all endpoint identities.

The certificate checker shares the low-level automata and relation-update code
with the producer; it is not an independently formalized proof kernel. The native
countergraph matcher is a separate search, and `tests.py` additionally interprets
regular expressions directly as finite binary relations, independently of those
automata. The mathematical proofs above establish the algorithm for all inputs;
finite tests establish the stated implementation checks, not that universal fact.

### 11.1 Unfamiliar positive input

Use public `x,u,v,y` and premise

\[
x\xrightarrow{(ab)^+}u,\qquad
u\xrightarrow{(c|d)^+}v,\qquad
v\xrightarrow{e^+}y.
\]

The conclusion has two branches, one for `t=c` and one for `t=d`:

\[
\exists z\quad
x\xrightarrow{(ab)^+}u\land
u\xrightarrow{(c|d)^*}z\land
z\xrightarrow t v\land
v\xrightarrow{e^+}y.
\]

The synthesis code receives only these expressions and public names. It derives
a valid table with **151 states, 203 transitions, and at most 22 simultaneous
profiles**. On fresh supplied words `ababab`, `cddccd`, `eeee`, it selects the
`d` branch and returns these exact native walks:

| Conclusion atom | Returned edge IDs |
|---|---|
| `(ab)+(x,u)` | `p0:0, p0:1, p0:2, p0:3, p0:4, p0:5` |
| `(c|d)*(u,z)` | `p1:0, p1:1, p1:2, p1:3, p1:4` |
| `d(z,v)` | `p1:5` |
| `e+(v,y)` | `p2:0, p2:1, p2:2, p2:3` |

Its shared choice is `z=v13`, with `x=v2,u=v0,v=v1,y=v3` in the example's native
vertex IDs. These identifiers are listed in `fresh.instance.json`; the witness
checker verifies their incidence directly.

The reader indexes 17 provided vertex records and 16 edge records, performs 16
supplied-walk validation lookups, 16 native-map lookups, materializes 16 expansion
edges, and replays 16 stored labels plus three delimiters. Reconstruction visits
20 product vertices and examines 16 stored edges. It outputs 16 edge references
and performs zero recipient-adjacency queries. These categories are separate;
the 16 output references are not counted as cost-free evidence.

The example then identifies **every native vertex** to one vertex. The exact
returned edge sequences still check as a witness. It also bijectively renames
every label, variable, vertex and edge, reverses the premise-atom order, and
synthesizes again. The renamed table has 197 states and 249 transitions; its
returned walks are exactly the renamed original walks. Semantic validity is
unchanged even though the chosen decomposition changes preparation size.

`fresh-panels.html` is generated from the actual problem, certificate, instance
and readback. It displays native routes and the traversed assembly rules with
inspectable profile annotations. `figures.html` gives the controls, the compatible
and incompatible joins, the local assembly operations, and the true-implication
indexing example. Their arrows distinguish native edges from already supplied
regular walks.

### 11.2 Checks performed

`tests.py` passed 589 regex-word checks, 362 expansion checks, 302 native witness
checks, 12 certificate checks, and rejection of six deliberately corrupted
certificates or witnesses. Cases include empty graphs and words, empty languages,
empty branches, loops, later epsilon identifications enabling new concatenations,
and arbitrary homomorphic identifications.

`lower_bound.py` checked 3,586 positive native indexing cases through `r=8`, every
pairwise distinguishing continuation in that range, padding and bijective
renaming. It checked 87,381 native fan cases through `k=8`. These are reproducible
finite checks; §§7–8 prove both bounds for every parameter.

The full required last-edge control also completed general saturation: 189 states,
209 transitions, and at most 2,478 profiles. Its fresh native readback keeps
prefixes `ababa` and `cbc`, both actual final `b` edges, and the supplied `ddd`
walk. The changed premise produces the checked six-edge countermodel.

The identity example has a three-state, three-transition finite assembly
certificate despite the proved absence of any finite concrete representative
catalogue. Running it with a one-state budget returns `UNKNOWN`; its checker
returns `NO_CLAIM`. These outcomes implement the requested status separation.

## 12. Closure of the requested issues

| Requested issue | Resolution |
|---|---|
| Derive representative panels without supplied generators or partition | Canonical word expansions and native introduce/edge/identify rules, §§2–3. |
| Coverage of every legal case | Explicit map from a received premise match to a canonical expansion and back, §2. |
| Substitution and endpoint identifications | Positive homomorphism transport, equality partitions, endpoint quotient closure, §§2–5. |
| Actual reader and native walks | Whole-profile valuation selection and charged product reconstruction, §5; executable readbacks, §11. |
| Canonical fixed pattern, disequality, free identity | §§2.1 and 9.1. |
| Last-edge prefixes and changed premise | Complete reader and six-vertex refutation, §6. |
| Directed cycles and finite catalogue indistinguishability | Divisibility classification and preserved predicates, §9.2. |
| Growing class, overlap and independent unbounded repetition | Full positive input class, §§1–3; explicit padded families, §§7–8. |
| Derived join information and finite bound | Compatible whole valuations plus product relations; (4)–(6). |
| Legal continuations defeating cheaper summaries | Exact subset decision bound and valid-implication witness bound, §§7–8. |
| False proof from separate atom generation | Universally successful local atoms with empty candidate intersection, §7. |
| Invalid / valid without representative form / undecided search | Checked countermodel, finite-concrete-catalogue obstruction, `UNKNOWN`, §§8.3 and 11. |
| Executable producer/checker, figures, unfamiliar case and re-encoding | Delivered standard-library programs and generated examples, §11 and README. |
| Preparation, retained information, inspections, rescans and output | Separate account in §§5 and 8, measured example in §11. |
| Comparison with symbolic methods | Exact computational tie and witness/provenance distinction, §10. |

No requested issue remains open in the stated graph/walk input class. No claim
is made that arbitrary new source laws, disequalities or simple-path semantics
inherit this positive-homomorphism construction.

## References

1. Daniela Florescu, Alon Levy, Dan Suciu. *Query Containment for Conjunctive Queries
   With Regular Expressions*. PODS 1998, 139–148. DOI:
   https://doi.org/10.1145/275487.275503. Author-hosted technical report:
   https://homes.cs.washington.edu/~suciu/paper-techrep.pdf.
2. Diego Figueira, Miguel Romero. *Conjunctive Regular Path Queries under Injective
   Semantics*. 2023. https://arxiv.org/pdf/2304.06232. Theorem 4.1 and Proposition
   4.2 discuss standard semantics as the comparison case.
3. Diego Figueira, Rémi Morvan, Miguel Romero. *Minimizing Conjunctive Regular Path
   Queries*. 2025. https://arxiv.org/pdf/2504.00612, Proposition 2.1.
4. Candidate proof auditing at commit `8138b9c`:
   https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8138b9c/tools/engines/free_visual_proofs/README.md.
5. Q145 at commit `8138b9c`:
   https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8138b9c/docs/research/open/Q145-request-01.md.
6. Q141 at commit `8138b9c`:
   https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8138b9c/archive/docs/research/archive/Q141-request-01.md.

The detailed reference audit is in `reference_notes.md`. All new mathematical
constructions and lower-bound arguments used in this answer are proved here;
citations identify the existing baseline and the compared project contracts.
