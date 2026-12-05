# Q188 round 2: independent mathematical audit

This report proves the frozen action rule and derives the five-cycle action
families from the native inequalities. It does not assume a supplied move
graph. The dependency-graph argument is a proof refinement of the frozen
interval rule: it computes the same atoms and does not alter the frozen
baseline action family. No future reader target or withheld variant was used
in this audit.

The accompanying complete program, `theory-check.py`, uses only the Python
standard library. Run it with:

```sh
python3 theory-check.py
```

`theory-check-results.json` records the result. The program independently
constructs the finite examples from their equations; it does not import the
figure, the producer, the native brief, or a target file. General claims below
have proofs. The finite checks test those claims on the stated instances and
supply exact enumeration counts.

## 1. Exact hypotheses and equality

Let the native states be a finite set

\[
X\subseteq\prod_{i\in V}D_i,
\]

where the finite index set \(V\) names native facts and each \(D_i\) is a
finite value set. Equality is equality of all named facts, unless the source
explicitly supplies another decidable native equality and an exact encoding
that respects it. In the five-cycle example, vertices and color labels are
fixed: rotating the vertices or permuting the colors gives a different
state, except when the resulting tuple is literally equal.

Let \(R\subseteq X\times X\) mean **authorization for one committed
replacement**. It is not enough for \(R(x,y)\) to mean that some permitted
route from \(x\) to \(y\) exists. Such a route must either be exposed with
its actual commitments or be covered by separate native authority permitting
one atomic replacement. A drawing does not supply that authority.

The native state must determine authorization. If authorization depends on
previous actions, reservations, evidence, or an outstanding obligation, those
facts must be retained in the state used by \(R\). A finite history monitor
can provide such an extension when it determines all future permissions.
An endpoint tuple that omits relevant history is insufficient. A continuous
path constraint likewise cannot be replaced by endpoint legality without a
proof that the displayed motion has a permitted continuation.

For \(x,y\in X\), define

\[
\Delta(x,y)=\{i:x_i\ne y_i\},\qquad
d(x,y)=|\Delta(x,y)|,
\]

and the target-aligned interval

\[
I(x,y)=\{z\in X:\forall i,\ z_i\in\{x_i,y_i\}\}.
\]

An interval state changes selected facts directly to their values in \(y\)
and leaves the remaining facts at their values in \(x\). It introduces no
third value. The interval is a tool for deriving actions; it is not assumed
to describe every lawful route between its endpoints.

## 2. Authorized interval atoms generate all native reachability

Define the nonidentity action relation

\[
A_R=\{(x,y)\in R:x\ne y\text{ and there is no }
z\in I(x,y)\setminus\{x,y\}
\text{ with }R(x,z)\land R(z,y)\}.
\]

Both authorization tests matter. A proper intermediate state alone does not
license either commitment under a restrictive \(R\).

**Theorem 1.** \(A_R^*=R^*\), where the star denotes reflexive transitive
closure.

**Proof.** For \(z\in I(x,y)\setminus\{x,y\}\), the two sets
\(\Delta(x,z)\) and \(\Delta(z,y)\) are nonempty, disjoint, and have union
\(\Delta(x,y)\). Thus both legs have strictly smaller positive distance
than \(x\to y\). Induct on \(d(x,y)\) for each nonidentity edge of
\(R\). If it is an atom, it is already an action. Otherwise its defining
factor \(z\) supplies two authorized smaller edges; apply the induction
hypothesis to each and concatenate at exactly \(z\). Every edge of \(R\)
therefore factors into a finite word of \(A_R\)-actions. Factor an arbitrary
\(R\)-route edge by edge to obtain \(R^*\subseteq A_R^*\). Conversely,
\(A_R\subseteq R\), so \(A_R^*\subseteq R^*\). Identity routes require no
actions. ∎

For the factorization of a single edge, each changed fact is written once,
directly to its final value. Consequently it uses at most \(d(x,y)\)
actions. A route assembled from several native edges may revisit a fact or
use other values.

This theorem does not say that the atom set has minimum cardinality, that
factorizations are unique, or that its controls are easy for a person to use.
With only one coordinate naming an entire state, every authorized
nonidentity edge would be an atom. The choice of meaningful native facts and
the derivation of a graphical binding therefore remain substantive parts of
the design. Explicit enumeration is a finite construction, not an efficiency
claim: the direct triple test takes at most a constant times
\(|X|^3|V|\) fact comparisons after \(R\) is available.

### 2.1 Why global coordinate-support minima are insufficient

Let

\[
X=\{(0,0),(1,0),(2,1),(2,2)\},\qquad R=X\times X.
\]

Suppose a rule retains \(x\to y\) only when its nonempty coordinate support
is inclusion-minimal among the supports of all possible changes from
\(x\). From either \((0,0)\) or \((1,0)\), the other state in that pair
changes only coordinate 0; every transition to the second pair changes both
coordinates and is discarded. From either \((2,1)\) or \((2,2)\), the
other state in that pair changes only coordinate 1; every transition to the
first pair is discarded. The retained graph has two two-state classes even
though all replacements are authorized.

The omitted bridge cannot be justified by the smaller support: its values
need not agree with the desired endpoint. For example, \((1,0)\) is not in
\(I((0,0),(2,1))\). Interval factorization retains the useful bridge. This
counterexample is checked by the accompanying program.

### 2.2 An exact maximum-write guarantee

Fix the native coordinates and count the number written by one committed
replacement. For each \(k\geq0\), let

\[
R_k=\{(x,y)\in R:d(x,y)\leq k\},\qquad
A_k=\{(x,y)\in A_R:d(x,y)\leq k\}.
\]

**Theorem 2.** \(A_{R_k}=A_k\) and \(A_k^*=R_k^*\).

**Proof.** For an \(R\)-edge with distance at most \(k\), every
target-aligned factor has both distances at most \(k\). It is therefore
factorable using two \(R\)-edges exactly when it is factorable using two
\(R_k\)-edges. This proves equality of atom sets. Apply Theorem 1 to
\(R_k\). ∎

It follows that the smallest \(k\) with \(A_k^*=R^*\) is the minimum
possible maximum number of writes among **all sets of authorized
one-commit replacements that preserve full native reachability**, measured
in these fixed coordinates. Indeed, any such action set \(B\) whose actions
write at most \(k\) satisfies \(B\subseteq R_k\), hence
\(B^*\subseteq R_k^*=A_k^*\). If \(A_k\) fails, every such \(B\) fails.
If it succeeds, \(A_k\) supplies a witness attaining that bound.

This is not an optimization over alternative fact encodings, arbitrary
gesture macros, number of controls, route length, or ergonomic cost. A macro
that performs several native commits must retain all of those commits; its
being activated by one click does not merge them into one native action.

The checker tests Theorems 1 and 2 on all \(2^{12}=4096\) directed
nonidentity authorization relations on the four Boolean two-coordinate
states, for bounds \(k=0,1,2\). Identity edges do not affect the statements.

## 3. A native construction for proper graph colorings

Let \(G=(V,E)\) be an undirected loop-free graph, and let \(X\) be its
proper colorings with fixed color labels. Assume first that every proper
coloring may be replaced simultaneously by every other proper coloring.

Given proper \(x,y\), form a directed graph on \(D=\Delta(x,y)\) by

\[
i\longrightarrow j
\quad\Longleftrightarrow\quad
\{i,j\}\in E\ \text{ and }\ y_i=x_j.
\]

An arc states a specific dependency: writing vertex \(i\) to its target
color while vertex \(j\) retains its old color would violate their edge
inequality. Such an arc cannot involve an unchanged vertex. If \(i\) were
unchanged, \(y_i=x_i=x_j\) would contradict properness of \(x\). If
\(j\) were unchanged, \(y_i=x_j=y_j\) would contradict properness of
\(y\). Restricting the graph to \(D\) therefore loses no dependency.

For \(U\subseteq D\), write \(h_U\) for the tuple that uses \(y_i\) at
\(i\in U\) and \(x_i\) elsewhere.

**Lemma 3.** \(h_U\) is proper if and only if

\[
\forall(i\to j),\quad i\in U\Longrightarrow j\in U.
\]

**Proof.** An edge whose vertices both retain their old values is proper
because \(x\) is proper. An edge whose vertices both have their target
values is proper because \(y\) is proper. On an edge with only \(i\)
updated, a conflict is exactly \(y_i=x_j\), which is exactly the arc
\(i\to j\) with \(i\in U\), \(j\notin U\). There is no other type of
edge assignment. ∎

Thus legal hybrid updates are exactly the subsets closed under outgoing
dependencies.

**Corollary 4.** For \(x\ne y\), the replacement \(x\to y\) is an
interval atom if and only if this dependency graph is strongly connected.

**Proof.** If the graph is strongly connected, every nonempty subset closed
under outgoing arcs equals all of \(D\): following paths from a vertex in
the subset reaches every vertex. Lemma 3 excludes every proper nonempty
hybrid. If the graph has more than one strongly connected component, its
condensation graph is a finite directed acyclic graph. A sink component is a
nonempty proper subset closed under outgoing arcs. Lemma 3 supplies a legal
nontrivial hybrid; unrestricted replacement authorizes both legs. ∎

### 3.1 The actual factorization order

Choose a sink strongly connected component, write precisely its vertices to
their target values, remove it from the pending dependency graph, and repeat.
After each step, the union of updated components is closed under outgoing
dependencies: every outgoing dependency of the new component ends either in
that component or in one already updated. Lemma 3 proves every committed
tuple proper. The source of the next step is the tuple just committed, not a
separately saved copy of the original source. When all components have been
updated, the tuple equals \(y\).

Each step is itself an interval atom. Within its chosen component, the old
values are still those of \(x\), the new values are those of \(y\), and
the dependency arcs are the original strongly connected arcs restricted to
that component. Corollary 4 therefore applies to the actual before and after
tuples for that step.

This derives grouping and a legal order from native incidence and equality
constraints. It does not first choose a menu of graphical moves and then
check its connectivity. A display may highlight exactly the vertices in a
derived strongly connected component; whether that display is useful still
depends on the chosen granularity policy and the figure's operation.

### 3.2 Permission and detour caveats

If native authority is precisely “proper endpoints and at most \(k\) writes
per commit,” Corollary 4 remains a correct atom test **for candidate edges
already satisfying that bound**. Every hybrid factor of such an edge also
satisfies the bound. Equivalently, its atoms are the unrestricted atoms of
size at most \(k\), by Theorem 2.

For a desired endpoint pair differing in more than \(k\) facts, the
dependency construction gives a target-aligned route if every strongly
connected component has size at most \(k\). If one has greater size, no
route that writes each changed fact only once, directly to its final value,
can obey the bound: the first updated vertex of that component forces all
vertices reachable from it to be updated in that same commit. This does
**not** prove that the target is unreachable by general routes. Intermediate
third colors or repeated writes may provide a route. The five-cycle's
four- and five-write atoms below demonstrate this distinction.

For any other restriction on \(R\), endpoint properness and the dependency
graph are insufficient by themselves. A proposed factor must pass both
\(R(x,z)\) and \(R(z,y)\). State-dependent or history-dependent restrictions
can forbid a proper hybrid's continuation, as Section 6.3 demonstrates.

## 4. Deriving the five-cycle actions

Use vertices \(0,\ldots,4\), edge set
\(\{\{i,i+1\bmod5\}:0\leq i<5\}\), and color labels \(0,1,2\).
Every proper tuple is an admissible state and every proper-to-proper
simultaneous replacement is natively authorized. The initial tuple is
\((0,1,2,0,1)\). The promised capability is every proper coloring from
every state subsequently reached; no particular target is needed to derive
the controls or prove that promise.

### 4.1 Thirty states and two one-vertex classes

For each oriented cycle edge define

\[
\epsilon_i(x)=
\begin{cases}
+1,&x_{i+1}-x_i\equiv1\pmod3,\\
-1,&x_{i+1}-x_i\equiv-1\pmod3.
\end{cases}
\]

The sum is a multiple of 3 because the color differences telescope modulo
3. It is odd and lies between \(-5\) and \(5\), so it equals \(-3\) or
\(+3\). Define

\[
W(x)=\frac13\sum_i\epsilon_i(x)\in\{-1,+1\}.
\]

For a fixed sign \(\sigma=W(x)\), exactly four increments equal
\(\sigma\) and one equals \(-\sigma\). The minority edge has five
possible positions; choosing \(x_0\) has three possibilities and determines
the remaining colors. Every such choice closes properly because the
increments sum to \(3\sigma\). There are therefore 15 states of each
sign and 30 states in total. Reversing the chosen cycle orientation or the
cyclic ordering of color labels may reverse the sign convention; it does
not invalidate the partition or change native equality.

A vertex can change alone precisely when its two neighbors have the same
color. If they differ, those two colors and its present color exhaust the
three labels. If they agree, exactly one different replacement color avoids
their common color. In terms of increments, legality is exactly that the
two incident increments are opposite. The change swaps them, moving the
minority edge by one position and preserving \(W\). There are exactly two
such changes per state, at the two vertices incident to the minority edge.

Move the minority edge forward at every step. When it crosses vertex
\(i\), that vertex changes by \(-\sigma\) modulo 3. After five steps
the minority edge returns to its original position and every color has
changed by \(-\sigma\). After fifteen steps both the minority position
and all colors return. There is no earlier return: the position first
repeats after a multiple of five steps, and the global color shift first
vanishes after three such circuits. Thus each sign class is one 15-cycle
under the one-vertex changes. Its maximum shortest-path distance is seven.

The five-step circuit also proves that every fixed coordinate assumes all
three colors within either sign class. Individual coordinate intentions are
therefore achievable while an arbitrary five-coordinate intention may be
unachievable with these actions.

### 4.2 The missing two-vertex coupling

If two changed vertices are nonadjacent, every edge constraint affected by
one has its other endpoint fixed independently of the other changed vertex.
A valid simultaneous change then factors into two valid single changes. It
cannot be a two-vertex interval atom.

If two changed vertices are adjacent, their dependency graph is strongly
connected exactly when both directed arcs are present. The equations are
\(y_i=x_j\) and \(y_j=x_i\): the change swaps their colors. Properness
before and after forces both exterior neighbors to have the third color.
In native cyclic order the pattern is therefore

\[
(a,b,c,a)\ \longmapsto\ (a,c,b,a),
\qquad a,b,c\text{ pairwise distinct}.
\]

The three edge increments along that path are equal, and all three reverse
sign under the swap. A coloring has one run of four majority increments, so
there are exactly two three-edge majority runs and exactly two such swaps
per state. Reversing their three increments changes the total from
\(3\sigma\) to \(-3\sigma\); each swap changes the sign of \(W\).

One swap therefore reaches the other 15-cycle. Single-vertex changes then
reach any target there. Within the original sign class, singles already
suffice. The two derived action kinds jointly connect all 30 states. This
proof gives a route of at most eight commits; the exact enumeration gives a
maximum of four for shortest routes using both kinds.

No one-commit action changing at most one coordinate can escape a sign
class: all such proper changes have just been classified. Two writes are
sufficient and one is insufficient. The frozen maximum-write policy
therefore selects \(k=2\), and Theorem 2 proves this bound optimal within
the stated fixed-coordinate, one-commit model.

### 4.3 All interval atoms, including lawful larger ones

The full frozen atom rule does not produce only those two small kinds. Its
complete output is:

| Facts written | Native description | Directed instances | Instances from each state |
|---:|---|---:|---:|
| 1 | Recolor a vertex whose two neighbors agree | 60 | 2 |
| 2 | Swap the two interior colors in \(a,b,c,a\) | 60 | 2 |
| 4 | Exchange the two colors on the four-vertex alternating path | 30 | 1 |
| 5 | Shift every vertex color by one vertex position, in either cycle direction | 60 | 2 |
| **Total** | | **210** | **7** |

Here “shift” means \(y_i=x_{i+1}\) or \(y_i=x_{i-1}\), not an arbitrary
renaming of the three color labels.

For completeness, the dependency lemma gives this classification. A
strongly connected dependency graph with a proper subset of the five
vertices must have a connected induced underlying subgraph, hence a path.
Every edge of a strongly connected directed path must occur in both
directions. Its equations force alternating old colors and exchange them
on the entire path. A three-vertex path would force its two exterior
vertices to have the same third color, but those exterior vertices are
adjacent in the five-cycle, contradicting properness. A four-vertex path
works exactly when the omitted vertex has the third color. Every proper
five-cycle uses each color at most twice, so its color multiplicities are
\(2,2,1\); the uniquely occurring color determines exactly one such
four-vertex path.

For a strongly connected dependency graph on all five vertices, an absent
undirected edge would leave a path that must be bidirected, forcing the
five old colors to alternate between two values. Its endpoints are adjacent
in the native five-cycle, which is impossible. If all five undirected edges
are present, strong connectivity implies a directed cycle in at least one
full cyclic direction: otherwise a missing forward arc and a missing
backward arc occur at different edges, and their cut prevents travel in one
direction between the resulting two vertex intervals. A full directed
cycle gives exactly \(y_i=x_{i+1}\) or \(y_i=x_{i-1}\). Both shifts are
proper and have strongly connected dependency graphs. They are distinct
because equality of the two shifts would force a constant coloring on a
cycle of odd length. These exhaust the five-write atoms.

The selected 120 directed actions are the 60 singles and 60 adjacent swaps.
The other 90 atoms remain authorized. Excluding them as individual gestures
is a declared granularity choice, not a claim of native impossibility. Their
endpoints are still reachable through smaller actions, possibly using
colors outside the original old/new interval. An interval atom is
irreducible under its specified target-aligned factorization test; it need
not be irreducible under every possible detour.

### 4.4 Exact coverage checks

The independent enumerator checks every ordered pair of the 30 states:

| Shortest number of selected commits | Ordered source-target pairs |
|---:|---:|
| 0 | 30 |
| 1 | 120 |
| 2 | 300 |
| 3 | 300 |
| 4 | 150 |
| **Total** | **900** |

It also checks the interval-atom/strong-connectivity equivalence for all
900 pairs, and constructs a sink-component factorization for each pair.
Those factorizations have 2,130 actual steps in total; every adjacent pair
of tuples is independently checked as an interval atom. These checks
supplement the general proofs above.

## 5. A route has one actual intermediate tuple per commitment

The state semantics needed by the figure are precise:

1. There is one current committed native tuple \(x\), with a revision
   identifier. Every control reads this tuple.
2. A preview records that revision and a proposed authorized replacement
   \(x\to y\). Previewing does not change the committed tuple.
3. Commit rechecks that the preview's source and revision equal the current
   tuple and revision, and that the current native permission authorizes
   the whole replacement. A stale preview is refused or recomputed before
   it can commit.
4. A simultaneous swap commits both new values in one step. The invalid
   half-swapped assignment is neither an intermediate native state nor a
   hidden committed state. Animation may illustrate a proposal, but it must
   not claim that an invalid intermediate drawing is a committed coloring.
5. After commit, \(y\) becomes the current tuple, all guards are regenerated
   from it, and the route record stores the actual source, target, revision,
   changed facts, new values, and permission check.
6. Consecutive route records satisfy literal equality
   \(\mathrm{after}_j=\mathrm{before}_{j+1}\), including relevant monitor or
   permission state. Starting a second intent uses this actual reached
   tuple. A reset is a new declared session, not an unrecorded transition.

A macro is a sequence of such records. Every commit remains visible in its
native witness even if one UI command activates the macro. A route hint may
select a currently available action, but its calculation does not itself
replace the native state or erase the route. These requirements are
implementation obligations; the algebraic coverage theorem alone does not
establish them.

## 6. Fair comparisons with single-goal controls

### 6.1 Individually adequate controllers can still fail jointly

The local single-vertex actions alone do not directly satisfy every
coordinate/color request in one action. To make a genuinely adequate
single-goal baseline, define five controllers, one for each vertex. Given a
requested color and the actual current state, each controller chooses a
shortest route in the one-vertex graph to a state with that vertex having
the requested color. Resolve ties by lexicographically ordered neighbors.
The controller exports every native commit along the route.

Every request has a solution because each coordinate takes all three values
in its current 15-cycle. Thus every controller fulfills its full declared
single-coordinate capability from every native state. Nonetheless, every
commit preserves \(W\), so every macro preserves \(W\), and any composition
of these controllers preserves \(W\). No composition reaches a target in
the other class. This is a failure of individual adequacy as a certificate
of joint adequacy; it is not a failure of endpoint properness.

`theory-check.py` implements this deterministic controller. It checks all
\(30\cdot5\cdot3=450\) requests, including zero-step requests whose value
is already correct, and their 900 constituent commits. Their endpoint
relation still has exactly the two 15-state classes: it preserves \(W\)
and includes every single-vertex edge as a one-step request.

These controllers make a particular intervention choice. They are not the
strongest possible single-goal completion baseline under the broad native
replacement authority.

### 6.2 All support-minimal single-goal completions are complete under broad authority

For each current \(x\), coordinate \(i\), and requested value \(a\), let

\[
F_{i,a}=\{z\in X:z_i=a\}.
\]

Expose every authorized completion \(z\in F_{i,a}\) whose changed support
\(\Delta(x,z)\) is inclusion-minimal among the supports of completions in
\(F_{i,a}\). Here all replacements in \(X\times X\) are authorized.
Inclusion-minimal support is not the same as minimum support cardinality;
the following guarantee requires the stated inclusion comparison.

**Theorem 5.** The union of all these single-goal completion controls reaches
every state of \(X\) from every other state, in at most \(|V|\) actions.

**Proof.** Fix a current \(x\) and desired \(y\). If unequal, choose
\(i\in\Delta(x,y)\) and request \(a=y_i\). The endpoint \(y\) is a
completion whose support is \(\Delta(x,y)\). Among completions whose
supports are subsets of this set, choose one, \(z\), with inclusion-minimal
support. It is also globally support-minimal for the request: any smaller
support would again be a subset of \(\Delta(x,y)\), contradicting the
choice. Therefore the control exposes it. It preserves every coordinate
already agreeing with \(y\) and makes coordinate \(i\) agree with \(y\).
The number of matching coordinates strictly increases. Repeat from the
actual reached tuple; after at most \(|V|\) steps every coordinate agrees.
All steps are authorized because replacement authority is unrestricted. ∎

The proof allows other still-incorrect coordinates to take values different
from both their current and final values. It does not require Boolean facts
or interval atoms. The repertoire must expose the relevant minimal
completions; choosing one arbitrary completion per goal can remove the
choice used in the proof.

On the five-cycle this strongest stated completion baseline has 240
distinct directed operations: 60 with support size 1, 120 with size 2, and
60 with size 3. It includes all 120 selected small interval atoms and is
therefore complete. These exact numbers are computed independently in
`theory-check.py`. A claim that single-goal completion methods inherently
fail on this brief would be false.

The derived joint policy gives a complete repertoire with maximum write
count 2 instead of 3 for this full completion repertoire, and 120 distinct
directed instances instead of 240. Instance counts do not measure how many
visible controls or schemas a designer needs, nor do they establish a
human-usability advantage. Both designs may compress their instances using
proven schemas.

### 6.3 Restrictive authority changes that theorem

Let \(X=\{00,10,01,11\}\) with the two native Boolean coordinates and

\[
R(x,y)\quad\Longleftrightarrow\quad
y\ne11\ \text{ or }\ x\in\{00,11\}.
\]

Every coordinate/value request has some authorized completion from every
state. For example, from \(10\) one may request second coordinate 1 and
obtain \(01\), while first coordinate 1 already holds. Analogous choices
cover the other states and goals.

From \(00\), requesting first coordinate 1 has the smaller completion
\(10\); requesting second coordinate 1 has the smaller completion \(01\).
The completion \(11\) is therefore not support-minimal for either goal.
After entering \(10\) or \(01\), committing to \(11\) is forbidden by
\(R\). The union of all authorized support-minimal single-goal completions
cannot reach \(11\) from \(00\), even though \(R(00,11)\) directly
authorizes that replacement.

The interval-atom rule retains \(00\to11\). Its possible proper hybrids
are \(10\) and \(01\), but neither may commit onward to \(11\). There
is no authorized two-leg factorization. This proves why the two-leg
authorization condition is essential and why Theorem 5 cannot be extended
to arbitrary \(R\). The checker verifies every assertion of this finite
counterexample.

## 7. What failure means

These three claims require different evidence:

| Failure type | Exact assertion | Required response |
|---|---|---|
| Native obstruction | The requested pair is outside \(R^*\) | Give an invariant or a closed exact reachable set, and an attainable alternative if one exists |
| Deliberate intervention exclusion | The pair is in \(R^*\) but outside the closure of the selected authorized action subset | Identify the selected restriction and the lawful additional actions or detours that remove it |
| Device or implementation limitation | A promised native route exists but the actual control mechanism cannot select or commit its needed actions | Identify the missing encoding, binding, input capability, or transaction facility; do not change native permission silently |

On the broad-authority five-cycle brief, restricting gestures to one vertex
is an intervention exclusion: opposite-sign states are natively reachable
by an authorized pair swap. If native authority itself is changed to at
most one vertex per commit, \(W\) becomes a genuine native obstruction to
those same targets; the 15 states of the current sign class remain
attainable. The equality of the two endpoint drawings in these discussions
does not determine which permission regime applies.

A single physical pointer does not by itself prevent a simultaneous native
replacement: selecting a derived pair-swap control can request one atomic
two-write transaction. Any claimed physical restriction must specify why
the available input or transaction mechanism cannot do that. Conversely,
drawing a bridge between vertices cannot grant a transaction that native
authority forbids.

## 8. The other baselines and the scope of discovery

Under the broad authority of this brief, direct native editing can specify
an entire proper target tuple and commit it in one transaction. A solver
can also compute that tuple and redraw it. These methods already have full
endpoint coverage. They are not unsound merely because the derived small
controls use more commits. Their comparison must distinguish endpoint
coverage, the work of specifying a target, visible intervention structure,
maximum simultaneous writes, and preservation of an actual route witness.
If a direct editor or solver is extended with the same derived actions and
the same commitment ledger, that work must be credited to it equally.

Searching a supplied grammar likewise has whatever expressiveness its
supplied productions grant. For a fair comparison, charge both approaches
for native laws, fact meanings, primitive command meanings, simultaneous
grouping, guards, geometry and selection bindings, rendering, the
granularity objective, and certification. The present derivation pays for
finite enumeration or native dependency reasoning, the interval policy,
the maximum-write objective, and the graphical binding from native vertices
and incidence. An equally expressive grammar can encode this construction;
there is no claim of being outside every possible grammar. Supplying the
two successful recoloring productions in advance would, however, prepay
the very discovery step this experiment is meant to test.

The scope of the three linked project references is compatible with this
distinction:

- [Inventing readings and actions, commit 6db7bdd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6db7bdd/docs/toolkit/inventing-readings-and-actions.md)
  describes lawful completion controls and the preceding tree and
  fixed-trace-matrix examples. Such completion constructions can be strong,
  as Theorem 5 shows. The new demand is to derive and compare a jointly
  adequate action repertoire prospectively, with unknown later intent and
  explicit commitment permission; the earlier work should not be described
  as having no composition result at all.
- [Native path spaces, commit 6db7bdd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6db7bdd/tools/engines/native_path_spaces/README.md)
  works from declared event, prerequisite and history constraints, including
  a supplied one-event move convention, and its lattice mode uses native
  cover relations. Its exact path and history treatment can verify derived
  controls downstream. Supplying those moves at the start would not
  establish their invention for this brief.
- [Path permissions, commit 6db7bdd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6db7bdd/tools/engines/path_permissions/README.md)
  starts with native generators and equality and asks what path conventions
  they license. Its warning against granting inverse or stronger path
  permissions by drawing is directly relevant. Its supplied-generator input
  is a different starting point from deriving the present action kinds.

The established mathematical result is finite constructive soundness and
joint coverage under exact hypotheses, together with a native derivation of
the five-cycle couplings and an exact optimum for the declared maximum-write
objective. An implemented figure must additionally demonstrate its controls,
post-freeze reader intent, actual route records, and behavior under changed
native assumptions. This report supplies the mathematical audit for those
demonstrations; it does not substitute a theorem for the operation evidence.
