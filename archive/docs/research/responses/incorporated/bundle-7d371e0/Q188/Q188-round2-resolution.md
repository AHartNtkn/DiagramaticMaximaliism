# Q188 round 2 — Resolution: inventing actions that work together

## Result and deliverables

A designer can derive a jointly sufficient family of discrete graphical actions from a finite native state law and actual one-commit authority. The construction below gives an exact factorization rule, a proof that its actions preserve all native reachability, a stated policy for choosing their granularity, and graphical bindings derived from native incidence.

The independent main brief is proper, labelled three-colorings of a five-cycle. Its source supplies edge inequalities, fixed labels, an initial tuple, and permission for any simultaneous proper-to-proper replacement. It supplies no recoloring moves, graphical controls, or future target. The derived figure exposes single-vertex changes and coupled adjacent swaps. Their maximum simultaneous write count is two; they jointly reach all 30 proper colorings from every proper starting coloring. A separate reader selected two targets after implementation freeze and constructed both through six actual commitments, with no reset between intentions.

The withheld briefs also found a real implementation gap: the frozen parser accepted but ignored an additional fixed-vertex law. The delivered version corrects that parser and its native predicates, recomputes the controls, and documents the original failure. It also corrects a coverage message that conflated native reachability with a stricter selected control policy. The original frozen implementation and its reader evidence remain unchanged.

Use **Q188-round2-figure.html** for the corrected offline figure. The complete package includes the frozen figure, complete source, native models, proofs, independent checkers, every route export, disclosure records, and this report. **Q188-round2-reader-route.json** is the six-step reader witness. No server, network connection, or package installation is needed to operate the HTML file.

All finite counts and implementation claims below are reproducible with the complete programs in the package. The principal independent checks are **verify-native.py**, **theory-check.py**, **verify-variants.py**, and **verify-evidence.py**. The full formal proofs are in **theory-audit.md** and **variant-theory-supplement.md**. Their scope is stated explicitly; this is not a claim of a universal interaction language or measured human usability.

## 1. What must be known before designing the controls

The applicability statement and design guidance were frozen before the separate brief author disclosed the mathematical instance. The required native input is:

1. A finite set of legal states \(X\subseteq\prod_{i\in V}D_i\), with named native coordinates, finite value domains, decidable legality, and exact native equality.
2. An initial legal state and a consequential capability quantified over later choices. A particular target is not needed during design.
3. An exact relation \(R(x,y)\) authorizing **one committed replacement**. Endpoint legality, permission for an atomic replacement, and permission for a sequence of smaller commitments are different assertions.
4. Enough decidability and finiteness to perform the construction on the selected instance.
5. Native incidence, order, or other relations when they belong to the subject. A move graph, successful route, graphical coordinate binding, action menu, and rule grouping writes into gestures are withheld.

If permission depends on history, the state used by \(R\) must retain the history information that determines future permission. An endpoint tuple that forgets that information cannot justify a continuation. A continuous-path brief would additionally require a native continuation argument. The present figure makes discrete commitments and makes no continuous-motion promise.

Native coordinates are substantive input. Renaming the entire state as one coordinate makes every nonidentity replacement a one-coordinate change and destroys the proposed granularity comparison. Here coordinate \(i\) is the color of the fixed native vertex \(i\), not an invented aggregate selected to make the result easy.

Throughout the theorem, equality is pointwise equality of the named values. A source defined by an equivalence relation requires a faithful canonical coordinate encoding before this construction applies; distinct stored tuples must not silently be treated as distinct native states when the source identifies them.

The designer adds a preference: minimize the largest number of native coordinate values changed in one commitment while preserving all native reachability. This preference is explicitly charged to the design. The native brief itself does not prefer small changes, short routes, or any particular visual grammar.

Evidence: **applicability-frozen.md**, **joint-design-guide-frozen.md**, **briefs/native-brief.md**, and **baseline-design-frozen.md**.

## 2. Constructive guidance and the joint-sufficiency theorem

For two states define

\[
\Delta(x,y)=\{i:x_i\ne y_i\},\qquad d(x,y)=|\Delta(x,y)|
\]

and the interval of legal old/new hybrids

\[
I(x,y)=\{z\in X:\forall i,\ z_i\in\{x_i,y_i\}\}.
\]

This interval records exact values. It does not merely record which coordinates might change.

Retain an authorized nonidentity replacement \(x\to y\) as an **interval atom** precisely when no \(z\in I(x,y)\setminus\{x,y\}\) satisfies both \(R(x,z)\) and \(R(z,y)\). Call the retained relation \(A_R\). Enumerate native states and apply these tests, or replace enumeration with proved native reasoning. No move graph is supplied to this step.

### Why the entire generated family suffices

For a nontrivial old/new hybrid \(z\),

\[
\Delta(x,z)\mathbin{\dot\cup}\Delta(z,y)=\Delta(x,y).
\]

Both sets are nonempty. Thus both authorized legs have strictly fewer changed coordinates than \(x\to y\). If a replacement is not an atom, recursively factor both legs. Induction on \(d(x,y)\) terminates, uses at most \(d(x,y)\) atoms for this original edge, and concatenates at the **same actual tuple \(z\)**. Every native edge factors this way.

Conversely, every generated action is authorized by \(R\). Therefore

\[
\boxed{A_R^*=R^*},
\]

where star means reflexive transitive closure. Neither symmetry nor transitivity of \(R\) is assumed. If the native relation itself cannot achieve the promised target, the construction preserves that obstruction.

A legal intermediate alone is insufficient. Both legs must be authorized. This is how the rule avoids treating an endpoint constraint as permission for an unavailable intervention.

### Choosing a smaller maximum write count

Let

\[
R_k=\{(x,y)\in R:d(x,y)\le k\},\qquad
A_k=\{(x,y)\in A_R:d(x,y)\le k\}.
\]

Every old/new factor of an edge of size at most \(k\) also has size at most \(k\). Hence

\[
A_{R_k}=A_k,\qquad A_k^*=R_k^*.
\]

Compute the least \(k\) for which \(A_k^*=R^*\). It is the minimum possible maximum write count among **all sets of authorized one-commit replacements preserving native reachability in these fixed coordinates**. Indeed, any competing set \(B\) bounded by \(k\) satisfies \(B\subseteq R_k\), so \(B^*\subseteq A_k^*\). A failed cutoff cannot be rescued by choosing different authorized transitions of the same size.

This is not an optimum over the number of controls, route length, visual layout, alternative coordinate encodings, or macros. A macro with several commitments remains several native steps even if one physical activation starts it. The task does not require a unique smallest action basis.

### A necessary correction to support-only minimization

Consider unrestricted replacement on

\[
X=\{(0,0),(1,0),(2,1),(2,2)\}.
\]

Keeping only globally inclusion-minimal nonempty changed-coordinate supports retains the one-coordinate edge within each displayed pair and discards every two-coordinate edge between pairs. It disconnects a natively complete family. The smaller edit can select the wrong value: \((1,0)\notin I((0,0),(2,1))\).

The interval rule tracks destination values and does not make that error. Both this example and all 4,096 directed nonidentity relations on the four Boolean two-coordinate states are checked independently; the cutoff theorem is checked for all three bounds \(k=0,1,2\), giving 12,288 restricted cases. These checks supplement the proofs.

## 3. Derive coupled changes from native color inequalities

The fresh source is

\[
V=\{0,1,2,3,4\},\quad
E=\{01,12,23,34,40\},\quad
c:V\to\{0,1,2\}.
\]

Legality means \(c_i\ne c_j\) for each \(ij\in E\). Native equality is pointwise equality: color permutations and rotations of vertex labels do not identify states. Initially,

\[
c^0=(0,1,2,0,1).
\]

Every pair of proper tuples is authorized as a simultaneous replacement. Every committed tuple must be proper. The capability is to construct any proper target selected later, then construct another target from the state actually reached.

The coupling calculation is native. Given proper \(x,y\), draw a dependency arc on changed vertices

\[
i\longrightarrow j
\quad\Longleftrightarrow\quad
ij\in E\ \text{and}\ y_i=x_j.
\]

The arc says that updating \(i\) while \(j\) retains its old value would violate their inequality. An old/new hybrid updating exactly \(U\subseteq\Delta(x,y)\) is proper **if and only if** every arc with source in \(U\) also has destination in \(U\).

To prove this, classify each edge by its two assigned values. Both old values satisfy \(x\); both new values satisfy \(y\); a mixed edge fails exactly when the displayed dependency crosses from updated to not-yet-updated. An unchanged vertex cannot create an omitted dependency: the corresponding equality would contradict properness of \(x\) or \(y\).

Consequently a proper-to-proper replacement is an interval atom exactly when its dependency graph is strongly connected. If there are several strongly connected components, update a sink component first, then a sink among the remaining components. At each commitment, all dependencies of newly updated vertices point to vertices updated at that commitment or earlier. The resulting tuples are proper, and each next commitment starts from the actual previous result.

These strongly connected groups are derived from color equalities and graph incidence. They are not predefined gestures. Their simultaneous necessity is relative to a direct change using only the specified old/new values: temporary third colors can permit a different route.

The full atom rule on this source gives:

| Values changed in one commitment | Derived native form | Directed instances |
|---:|---|---:|
| 1 | Recolor a vertex whose two neighbors agree | 60 |
| 2 | Swap the interior colors in \(a,b,c,a\), with \(a,b,c\) distinct | 60 |
| 4 | Exchange the two colors on the four-vertex alternating path | 30 |
| 5 | Shift all colors by one vertex position, in either cycle direction | 60 |
| **Total** | | **210** |

The four- and five-write atoms are lawful. The granularity policy, rather than the interval rule alone, selects only the 120 actions of size at most two. Their excluded direct transitions can still be realized by smaller actions using detours.

Evidence: the dependency proof and complete classification are in **theory-audit.md**. **verify-native.py** checks the equivalence against all native endpoint pairs and all 12,600 relevant hybrid tests.

## 4. Why individually adequate controls do not establish joint usefulness

Orient the native cycle \(0\to1\to2\to3\to4\to0\), and use the declared color order \(0\to1\to2\to0\). Define

\[
\epsilon_i(c)=
\begin{cases}
+1,&c_{i+1}-c_i\equiv1\pmod3,\\
-1,&c_{i+1}-c_i\equiv-1\pmod3,
\end{cases}
\qquad
W(c)=\frac13\sum_i\epsilon_i(c).
\]

The sum is divisible by three, odd, and between \(-5\) and \(5\); it is therefore \(\pm3\). Thus \(W\in\{-1,+1\}\). Each state has four increments of one sign and one of the other sign. Choosing the minority edge in five ways and \(c_0\) in three ways gives 15 states of each sign, hence 30 states.

A single-vertex recoloring is legal exactly when its two neighbors agree. It swaps two opposite increments and moves the minority edge by one position, preserving \(W\). Moving the minority edge once around the cycle changes every vertex color by the same nonzero amount modulo three. Three circuits return to the original tuple. Each sign class is therefore one 15-cycle, of diameter seven.

Every individual vertex takes all three colors within either class. This gives five adequate single-goal controllers: for a requested vertex color, follow a shortest one-vertex route to a state satisfying that request, with a fixed tie rule, and export every commitment. Each controller fulfills every one of its individual requests from every legal state. Yet any composition of them preserves \(W\); it cannot realize an arbitrary joint five-vertex target. **theory-check.py** constructs all 450 requests and checks their 900 constituent commitments.

The missing coupling is forced by the dependency calculation. Two nonadjacent changed vertices factor into valid singles. Two adjacent changed vertices are irreducible exactly when they exchange colors and their exterior neighbors have the same third color:

\[
(a,b,c,a)\longmapsto(a,c,b,a).
\]

This reverses three equal increments, so it changes \(W\)'s sign. There are two such swaps from every state. One swap enters the other 15-cycle; singles reach every state there. These two kinds of action jointly suffice. The structural argument gives a bound of eight steps, while exact enumeration and actual control execution give the sharper bound of four.

| Selected cutoff | Directed actions | Reachability classes | Ordered pairs reached |
|---:|---:|---|---:|
| 1 | 60 | 15 and 15 | 450 |
| 2 | 120 | 30 | 900 |
| 3 | 120 | 30 | 900 |
| 4 | 150 | 30 | 900 |
| 5 | 210 | 30 | 900 |

The chosen cutoff is two. One is insufficient for every possible authorized one-write control family, not just for a poor choice of single-vertex buttons.

If the purpose changes to satisfying one coordinate/color request without preserving other desired coordinates, the single-vertex controllers already suffice. Full joint-target coverage is the additional obligation that warrants the bridge controls here.

## 5. The operable figure and its commitment semantics

![Initial native graph and derived controls](Q188-round2-controls.png)

The drawing uses the native cycle. A numbered disc denotes the color value at its labelled vertex. Numeric labels remain authoritative independently of display color. An enabled vertex rim binds a click to its unique generated single-vertex replacement. A bridge grip lies on the native edge joining the two values changed by its generated swap. The labelled list exposes the same actions and supports keyboard selection.

From the initial tuple, the complete default menu is:

| Drawn control | Exact committed result |
|---|---|
| Vertex 0, change \(0\to2\) | \((2,1,2,0,1)\) |
| Vertex 4, change \(1\to2\) | \((0,1,2,0,2)\) |
| Bridge 1–2, swap \(1\leftrightarrow2\) | \((0,2,1,0,1)\) |
| Bridge 2–3, swap \(2\leftrightarrow0\) | \((0,1,0,2,1)\) |

The input brief supplied none of these transitions or bindings.

A focus or hover previews the complete native change, its exact before/after tuples, and dependency arcs. It does not change the committed tuple. Activating a grip, its equivalent button, or the selected preview rechecks the current revision, source tuple, and native permission, then commits the entire authorized replacement.

For the initial bridge 1–2, committing only vertex 1 first would make it equal to the old vertex 2; committing only vertex 2 first would make it equal to the old vertex 1. Neither half-swap is an intermediate committed coloring. The bridge requests one native two-write transaction, which the baseline source authorizes.

All controls read one stored current tuple. After a commitment, their guards and meanings are regenerated from its actual result. Retained controls from a previous revision are refused. Choosing a new target does not reset the tuple, change authority, or erase the route.

A route hint searches the already derived action family and previews its next exposed action. It never installs a completed target or commits a macro automatically. The reader separately commits every step. Reverse-last-step appends an authorized reverse commitment. Explicit new trials state new initial assumptions; changes of native permission retain the actual tuple and begin a separately labelled evidence segment.

The witness records the source model, initial tuple, each actual before/after tuple, exact changed indices and values, dependency arcs, commitment number, live revision guards, and control budget. Consecutive records satisfy literal equality

\[
\mathrm{after}_j=\mathrm{before}_{j+1}.
\]

Pointer coordinates select categorical controls; they do not approximate native color values. A single pointer can select a two-write transaction. A physical device limited to sequential one-value commitments could not implement these bridges under an all-committed-states-proper requirement. That would be a device limitation unless the native authority itself imposed the same restriction. No bridge drawing grants stronger native authority.

## 6. Fresh reader intentions and the actual recovered route

The brief author selected the following two native targets **after implementation freeze and before inspecting the figure, action information, API instructions, or implementation tests**:

\[
t_1=(0,2,1,0,2),\qquad t_2=(2,0,2,1,0).
\]

The second target was to be pursued from the first actual result. The first keeps vertices 0 and 3 and changes the other three values. The second differs at every vertex from the first. Neither target nor a successful route was supplied during control design.

The reader operated the exact frozen HTML script through its drawn control handlers. Predictions of changed values and resulting tuples were recorded before each activation.

| Commit | Actual source | Drawn action | Actual result |
|---:|---|---|---|
| 1 | \((0,1,2,0,1)\) | Bridge 1–2 | \((0,2,1,0,1)\) |
| 2 | \((0,2,1,0,1)\) | Vertex 4: \(1\to2\) | \((0,2,1,0,2)=t_1\) |
| 3 | \((0,2,1,0,2)\) | Bridge 1–2 | \((0,1,2,0,2)\) |
| 4 | \((0,1,2,0,2)\) | Vertex 3: \(0\to1\) | \((0,1,2,1,2)\) |
| 5 | \((0,1,2,1,2)\) | Bridge 0–4 | \((2,1,2,1,0)\) |
| 6 | \((2,1,2,1,0)\) | Vertex 1: \(1\to0\) | \((2,0,2,1,0)=t_2\) |

The first two controls were selected without route hints. For the second intent, the reader used four visible next-action hints, inspected each exact preview, and activated its corresponding drawn grip. There were no resets, source changes, permission changes, or control-policy changes.

This route also exhibits the distinction between a direct atom and an arbitrary route. The direct replacement \(t_1\to t_2\) has a strongly connected five-vertex dependency graph. Under the selected two-write policy, vertex 1 temporarily takes color 1, which is neither its old value 2 nor final value 0, and is written again at the final step. The route leaves the old/new interval while respecting every actual native commitment.

Every predicted tuple matched the actual readback. The independent Python checker validates all six records, all five edge inequalities after every commit, the exact writes and dependencies, and the continuity between the two intentions.

The evidence is a model-agent reader using actual bound DOM events in an explicit test double. It is not a human trial or a real-browser layout test. The first route is manual within the available controls; the second uses the documented hint facility. Those limits and the reader's native prior knowledge are recorded in **reader-review.md**. **reader-operation.js** is a complete replay; **reader-route.json** is the unaltered export; **reader-event-predictions.jsonl** records the pre-commit predictions.

## 7. Changed native briefs and the corrected implementation

The separate brief author fixed three variations before receiving the producer's control design. They were disclosed only after the original implementation freeze.

| Brief | Native law and authority | Legal states | Reachable from the initial tuple | Automatic cutoff | Outcome |
|---|---|---:|---:|---:|---|
| Baseline | \(C_5\), three colors; any proper replacement | 30 | 30 | 2 | Every proper target |
| A | Same states; at most one changed vertex per commit | 30 | 15 | 1 | Opposite-\(W\) targets are natively obstructed |
| B | \(C_4\), initial \((0,1,0,1)\); at most one changed vertex per commit | 18 | 18 | 1 | Single changes suffice for every proper target |
| C | Baseline plus native law \(c_0=0\); any legal replacement | 10 | 10 | 2 | Corrected parser enforces the law and derives the smaller family |

### A. Actual permission removes the baseline bridge authority

The single-vertex invariant now proves a **native obstruction**. The first reader target \(t_1\), which the broad-authority figure reaches in two commits, is impossible from \(c^0\) under this authority because its \(W\) sign differs.

The attainable alternative is the entire 15-state class with the initial sign. The frozen implementation correctly reports the obstruction and retains the actual tuple. A separate operated route reached \((1,2,1,2,0)\) in seven authorized singleton commits. Its complete tuples are in **variant-operation-witnesses.json**.

Allowing the user to select a larger gesture budget does not create unauthorized pair transactions. Changing the source's native authorization to unrestricted replacement is explicitly a different native problem, not a solution under the one-write law.

### B. The changed instance removes that obstruction

For a proper three-coloring of a four-cycle, at least one pair of opposite vertices agrees. If the other opposite pair differs, recoloring one of its vertices to the other's value is legal because both neighbors have the same third color. This reaches an alternating state \((a,b,a,b)\), \(a\ne b\).

An alternating state's even-position color can be changed to the third color by two legal one-vertex commits while the odd-position color stays fixed; the odd-position color can be changed in the corresponding way. The six possible ordered pairs \((a,b)\) form a connected six-cycle under these common-parity color changes. The intervening states supply two length-two paths along each edge of that cycle. Hence all 18 states are connected under single changes, with exact diameter six. The full argument is in **variant-theory-supplement.md**.

Every proper \(C_4\) coloring has \(W=0\); the five-cycle's two-sign argument does not apply. The frozen compiler, without a special \(C_4\) move menu, derives 48 directed singleton actions and full coverage. The operated change \((0,1,0,1)\to(1,0,1,0)\) uses six actual singleton commitments, recorded in the variant witness.

### C. A fixed native value requires a genuine predicate change

The original implementation did not support unary fixed-value laws. Supplying a fixed map was accepted but ignored: it still enumerated 30 states, of which 20 violated \(c_0=0\), and still exposed the initial vertex-0 recoloring. This is recorded as an original schema failure, not as a successful blind test or a native obstruction.

The corrected source schema accepts an explicit map from native vertex labels to fixed color values. Validation checks its labels, colors, and initial tuple. Enumeration and endpoint legality enforce the map. Targets, new trials, all simultaneous couplings, and witness checks use that same law. Unsupported source fields are rejected instead of silently dropping constraints.

The action derivation itself is unchanged. If both endpoints satisfy a fixed-value law, every old/new hybrid satisfies it; the dependency lemma and reachability proofs remain valid. Recompilation gives ten states and 30 atoms, with arities \(1:16,\ 2:12,\ 4:2\). The selected two-write family has 28 directed actions and reaches all 100 ordered pairs. Its single-write restriction gives two five-state paths.

![Variant C: the fixed native value and rederived controls](variant-c-initial.png)

The initial vertex 0 is labelled “fixed = 0”; it has no recoloring grip. The available actions are the vertex-4 change and bridges 1–2 and 2–3. Every possible generated coupling preserves vertex 0, including couplings not currently displayed. All 100 ordered routes were executed and independently checked, comprising 172 commitments and maximum shortest length four.

### A separate coverage-message correction

The original statement that the figure exposed “exactly” the attainable native classes was false when both native authority and the chosen control budget were restricted. With native bound one and control budget zero, 15 states are natively reachable but only the current state is exposed.

The corrected version reports both quantities separately: native operations reach 15 of 30 states; the stricter controls reach one of those 15. Restoring automatic controls recovers the native 15-state class, while the native obstruction remains. The original target classification and native transition guard were already correct.

The two corrections, original failure reproductions, before/after hashes, and unchanged frozen files are documented in **implementation-changes.md** and **implementation-theory-audit.md**.

## 8. Fair comparisons

### Direct editing and solver-produced redrawings

Under the baseline authority, a direct editor can accept the entire proper target tuple and commit it in **one transaction**. It is incorrect to charge that editor five invalid sequential writes merely because five coordinates differ. A solver can also compute and redraw a proper endpoint; with the same atomic authority, that one-step replacement is valid.

The derived figure does not improve their endpoint expressivity. It supplies a native decomposition, a bound on simultaneous changed facts, visible coupled controls, and an explicit route with commitments. If a direct editor or solver is extended to derive the same actions, preserve the same record, and support the same physical bindings, that work receives equal credit.

Under Variant A, endpoint solving alone cannot certify a route. A proper opposite-sign endpoint exists but is unreachable under the actual one-write authority. A solver that searches the native transitions and exports the intermediate states can correctly prove that obstruction or produce an attainable route.

### The strongest single-goal completion baseline is complete under broad authority

There is an important distinction between the individually adequate same-\(W\) controllers in Section 4 and exposing **all inclusion-minimal-support completions for every coordinate/value request**.

The latter is complete whenever every legal-to-legal replacement is authorized. To reach \(y\) from current \(x\), select a mismatching coordinate \(i\) and request \(y_i\). The target \(y\) is one completion. Choose an inclusion-minimal completion \(z\) whose support is a subset of \(\Delta(x,y)\). Any globally smaller support would also be such a subset, so \(z\) is among the exposed minima. It preserves every coordinate already agreeing with \(y\) and fixes \(i\). Agreement strictly increases. Repeat from the actual result; at most \(|V|\) actions suffice.

This proof requires retaining the relevant alternatives. Choosing an arbitrary single completion per request does not inherit its guarantee. It also requires inclusion-minimal supports, not a substituted claim about all minimum-cardinality choices.

On the five-cycle, the full completion repertoire has 240 distinct directed operations: 60 of arity one, 120 of arity two, and 60 of arity three. It includes all 120 selected small interval atoms and is complete. The present policy improves the maximum write count from three to two for that full repertoire and derives its joint certificate. It does not establish a measured usability advantage.

For general state-dependent authority, even all authorized single-goal minima can fail. On \(X=\{00,10,01,11\}\), let

\[
R(x,y)\iff y\ne11\ \text{or}\ x\in\{00,11\}.
\]

Every coordinate/value request has some authorized completion from every state. From \(00\), the one-coordinate completions \(10\) and \(01\) suppress \(11\) as a support-minimal answer. Neither intermediate may then commit to \(11\). Their full single-goal union misses the directly authorized \(00\to11\). The interval rule keeps that edge because neither proper hybrid has an authorized continuation. The proof and executable counterexample are in **theory-audit.md** and both native checkers.

### Resource accounting for a supplied action grammar

| Resource or obligation | Derived figure | Direct edit / solve and redraw | Supplied grammar / single-goal controls |
|---|---|---|---|
| Native laws, equality, authority | Given by the same brief | Given on the same basis | Given on the same basis |
| Meaning of native coordinates | Fixed vertex/color relation | Same relation in input fields or solver variables | Same relation in productions or goals |
| Simultaneous grouping | Derived by authorized factorization and dependencies | Whole-tuple transaction is an explicit policy | Supplied productions or completion policy must be charged |
| Granularity preference | Minimum maximum writes preserving native reachability | One endpoint transaction may change all vertices | Whatever the supplied repertoire licenses |
| Graphical selection bindings | Native vertices, native edges, exact labelled outcomes | Tuple editor and redraw binding | Production/goal selection and outcome binding |
| Route and intermediate commitments | Actual contiguous record, independently checked | Must be added when a multi-step route is claimed | Must retain the same actual states across productions |
| Coverage | Proved and exhaustively checked for the stated source | Full endpoint coverage under broad replacement | Depends on the supplied repertoire; strong completion baseline credited above |

A grammar can encode the derived rules. There is no claim to escape every possible grammar. Supplying the successful vertex and bridge productions at the start would prepay the discovery step being evaluated. The present experiment derives those productions from native laws, then performs route search downstream.

The three linked project references are used on this basis:

- [Inventing readings and actions, commit 6db7bdd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6db7bdd/docs/toolkit/inventing-readings-and-actions.md) develops lawful completion controls and the preceding examples. Its single-goal methods should receive their actual composition guarantees, including the broad-authority theorem above.
- [Native path spaces, commit 6db7bdd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6db7bdd/tools/engines/native_path_spaces/README.md) works from declared event, prerequisite, history, or native cover conventions. It can check the resulting route space after actions have been derived.
- [Path permissions, commit 6db7bdd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6db7bdd/tools/engines/path_permissions/README.md) starts from native generators and equality and determines licensed path conventions. Its warning against obtaining stronger permissions merely by drawing is respected here.

## 9. Native obstruction, selected exclusion, and device limitation

The classifications are different mathematical claims:

| Classification | Exact claim | Demonstrated response |
|---|---|---|
| Native obstruction | The target is outside \(R^*\) | Variant A: \(W\) invariant, 15 attainable states, explicit attainable route |
| Chosen control exclusion | The target is in \(R^*\) but outside the selected action closure | Baseline with cutoff one: two classes; derived bridges restore full coverage |
| Implementation or device limitation | Native permission admits a required route, but the concrete mechanism cannot express or execute it | Original fixed-law parser failed its new source; corrected predicate and binding are explicit |
| Computation limit | The implementation declines to enumerate a larger exact instance | Guard reports its finite limit without asserting native impossibility |

The implemented source language is finite graph coloring with optional fixed-value laws and a changed-coordinate bound. The generic theorem permits a wider finite native predicate and relation, but this application does not pretend to parse arbitrary mathematics from extra JSON fields.

The application limits are eight vertices, six color labels, 10,000 candidate assignments after fixed domains are applied, and 120 legal states. These are implementation bounds, not native theorems. The general construction is exact but can require cubic work in the number of legal states for the direct interval test, in addition to enumeration and reachability. No claim of scalability to arbitrary large instances is made.

## 10. Evidence, chronology, and reproducibility

### Disclosure order

| Stage | What had been fixed | What remained withheld |
|---|---|---|
| Applicability freeze | Finite native-state and actual-authority conditions | Instance, controls, targets |
| Guide freeze | Interval rule, commitment requirements, coverage obligation | Independently selected instance |
| Native brief disclosure | \(C_5\), inequalities, initial tuple, broad authority, later-target capability | Moves, graphics, actual target, variants |
| Baseline design freeze | Derived actions, cutoff policy, intended graphical bindings | Variants and actual reader targets |
| Implementation freeze | Complete original HTML and event semantics | Variants and separately chosen targets |
| Reader-intent freeze | Two native target tuples | Reader had not inspected figure or action information |
| Operation and variant evaluation | Exact frozen baseline reader trial; A/B evaluation | No further withheld items |
| Explicit correction | Fixed-law extension and coverage-message repair | No blind-success claim for the corrected C case |

The native brief was deliberately chosen for tractability and sensitivity to locality after the applicability conditions were read. This was a separate model-agent procedure, not random sampling or a human-subject experiment. The source author had native mathematical knowledge. The reader targets were selected from native inequalities, without a route or action menu. The records establish the reported workflow; they are not an independent external attestation of research blinding.

Selected SHA-256 records:

| Artifact | SHA-256 |
|---|---|
| Applicability | 333e5d98f6a5ac071127bc2b3e6a911a8769028c6e8f894cb7e7c55f5884ca4a |
| Frozen design guide | 35606a7c1203b0a4319bf95cc1e7934ccab35d82aa58e71e19d37def9a66aed2 |
| Native brief | 4c132c337f659565b97a91cdabd9af2988939b94b1d44d2f5f10fe8af473a506 |
| Withheld variants | fc97006ade6adf06cfaef1f23cbb94d43f435bf8123398f4ba018570ebcd997c |
| Original figure | 98126693b466d631fab24a85867a1312d7273d53d6f9b4f3ff9af80e124fd249 |
| Reader intentions | 4cf50afd58c7232699d0b902cd9d16c6380579bb535fde96b80427bd78be9f71 |
| Corrected figure | 84ec35eb3df266f93bd0627dbfa079fca8e0a231e284c2396c7cf88e47868024 |

### Verification results

| Check | Result |
|---|---|
| All baseline raw assignments | 243 examined; 30 proper states |
| Full native/atom derivation | 870 nonidentity authorized pairs; 210 atoms |
| Independent hybrid/dependency tests | 12,600 checks passed |
| General finite relation regression | All 4,096 four-state directed relations; all 12,288 cutoff cases |
| Actual baseline drawn-control routes | All 900 ordered pairs on each implementation; 2,220 commitments per run; maximum four |
| Baseline event scenarios | 29 checks, including stale controls, focus, keyboard, hints, reversals, permission segments |
| Fresh reader operation | Two targets; six commits; four explicit hint uses; no reset |
| Native variants | A, B, C state sets, atoms, dependencies, reachability matched independently |
| Corrected schema/event scenarios | 16 checks |
| Actual fixed-law routes | All 100 ordered pairs; 172 commitments; vertex 0 never changed |
| Corrupted native witnesses | 11 deliberately corrupted records rejected |
| Prompt's matching control | Reproduced native obstruction and chord-enabled two-step route |

The prompt's six-cycle matching example is checked only as a control. The checker finds its two perfect matchings, no four-cycle exchange between them, and, after adding edge 03, the route through \(\{03,12,45\}\). This supplied example is not counted as discovery evidence.

The actual HTML scripts and their bound events were executed using an explicit DOM test double. The initial and fixed-law SVGs were serialized from the actual figure nodes, rendered, and inspected. Browser layout, browser-specific input behavior, physical pointer accuracy, and human usability were not tested. The mathematical proof, native checks, actual application event execution, and rendered control geometry are separate evidence.

From the extracted package, run:

~~~bash
cd q188-round2
python3 run-verification.py
~~~

The runner uses Python and Node standard libraries, executes the complete checks in dependency order, and stops on any failure. It regenerates the independent fixture, event evidence, all ordered route exports, reader replay, variant results, and final native validation. No browser installation is needed for these stated checks.

For a newly exported route, run:

~~~bash
python3 verify-native.py --witness Q188-native-route.json
~~~

That validator independently checks native predicates, fixed laws, authority, interval-atom membership, exact changed values, declared budget, actual source continuity, target status, and retained evidence segments.

## 11. Closure of the request

| Requested obligation | Resolution |
|---|---|
| Native starting source and actual authority | Section 1 and independent brief; no supplied small-move menu |
| Applicability stated before independent application | Recorded freezes and separate native-brief author |
| Constructive invention of action meanings and grouping | Authorized interval factorization; native dependency/SCC derivation |
| Actions jointly achieve a consequential range | \(A_R^*=R^*\); minimum-write policy; all 30 baseline states |
| Competing granularities and failure of individual adequacy | Two single-write classes; individually adequate same-\(W\) goal controllers; bridge coupling |
| Controls drawn and operable | Complete HTML, native vertex/edge grips, exact readback, keyboard alternatives |
| Previously unspecified reader intent | Post-freeze two-target record and six-commit operation |
| Actual intermediate states and commitments | Contiguous exported tuples, guards, independent native validation |
| Atomic replacement distinguished from preview or macro | One two-write transaction; no half-swap commit; hints only preview |
| Changed permission, instance, or purpose | A/B/C and narrower coordinate-goal purpose; original C failure corrected |
| Native obstruction versus policy or physical limitation | Explicit classifications, invariant, attainable alternative, parser correction |
| Fair baselines and grammar cost | Whole-tuple one-commit editing credited; strongest completion baseline proved complete; supplied meanings charged |
| Complete reproducible deliverable | Full implementations, proofs, inputs, outputs, checkers, reader replay and package manifest |

The established scope is a complete constructive solution for the stated finite native setting, with an implemented and operated fresh example, exact joint-coverage results, and corrected behavior for all disclosed variants. No listed obligation remains an unimplemented placeholder.

