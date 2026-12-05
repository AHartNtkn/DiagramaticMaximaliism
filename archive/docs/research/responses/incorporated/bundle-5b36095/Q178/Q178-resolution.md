# Q178 · Deriving a selectable kind and its licenses

## Disposition

The requested construction exists for **finite support tasks with finitely monitored continuing uses and bounded native responses**. It derives the feature extension, its exact native reading, all permitted continuations, and all authorized implementations of a stated native effect. No catalogue of feature kinds, feature transport, or feature edit implementation is an input.

There is no unconditional construction of *one intended* selectable kind, one successor, or one interpretation of an unspecified gesture. The obstruction is missing information, not merely computational expense. This report gives an exact information criterion, a finite constructive theorem, two independently specified subjects, executable readers and native edit scripts, and counterexamples separating the conclusions that the inputs do and do not warrant.

The structural step is:

> Compile a native-use task into all its native support certificates; equip those certificates with a recovery procedure; then retain exactly the continuation and intervention responses that satisfy the entire task on actual native traces. Quotient auxiliary records only when recovery and future use remain well defined.

The result is a task-relative, possibly branching and partial selection discipline. It is not an assertion of canonical identity through every change. All mathematical claims below are proved here. The accompanying executable checks the stated finite examples independently of the figures.

## 1. What is supplied, and what is derived

### 1.1 An identifiable class of briefs

A **finite support-task brief** supplies the following data.

1. **Native semantics.** A finite set of native states $X$; a finite, typed universe $U$ of native identifiers; the identifiers currently live at each state; native relations and observations; and deterministic partial native acts. Each act specifies its actual effect, including identifier survival or renaming. An edge deletion, for example, preserves vertex identifiers. Replacing the fields of an indexed equation can preserve its row identifier without preserving its equation.
2. **Native-use requirements.** A reader is to choose native identifiers, answer membership questions about that choice, and satisfy formulas built from native equality, relations and observations. The task may require inclusion maximality, inclusion minimality, or neither. These are purposes, not consequences of the native subject alone.
3. **Continuing uses.** A finite monitor describes the required native readings and native effects after allowed external changes or reader requests. Its vocabulary refers to native identifiers, the reader's previous membership answers, retained native data, and actual source traces. Examples are “introduce no new participants,” “keep this designated participant,” “continue explaining a contradiction involving these indexed equations,” and “keep equation $d$ available.” It does not name successor features or feature-level transports.
4. **Authority and resources.** Which native acts are authorized at each step, a finite resource state, a maximum response length $B$, permitted retained data, and any requirements on intermediate observations. A required response has a finite deadline; indefinite postponement is not success.
5. **Invariance.** Which native renamings preserve the brief. If an identifier has a priority, that priority is additional task data. The renderer's enumeration order is not a priority.

The possible source states may be given explicitly or enumerated from a finite native signature and fixed bounds. For example, all simple graphs on a fixed finite vertex set form such an arena; indexed equations over a fixed finite field, with boundedly many row identifiers and variables, do also. The construction is uniform in those finite bounds.

The monitor can be compiled from explicit finite native predicates and finite state variables. Supplying an opaque predicate called “the desired feature,” an arbitrary feature transition table, or a feature-level update implementation would not meet this theorem's input conditions. Every predicate used in the examples below is expanded into native tests.

### 1.2 The design choices are explicit

The restriction to supports $S\subseteq U$ is the scope of the positive theorem. It covers collections of native elements and sets of native premises. For tasks about typed tuples, take the finite universe to be the disjoint union of the required typed tuple domains; a support is then a finite relation. The tuple arities must be declared. This does not claim to infer arbitrary higher-order syntax.

Other explicit choices are the task's extremality requirement, intended temporal obligations, allowed retained data, observation boundaries, resource bounds, and any optimization objective. No minimum-cardinality principle follows from inclusion minimality. No largest-cardinality principle follows from inclusion maximality. No lexicographic tie-break follows from native identifiers having printed names.

These requirements can force a useful extension without supplying its mathematical name. “All displayed participants are mutually compatible, and no further native participant can be added” forces maximal cliques. “These premises rule out every assignment, and no proper selection still does so” forces minimal inconsistent sets. The construction discovers those extensions from native tests; it does not ask the author to choose “clique” or “inconsistent core” from a feature list.

### 1.3 What the output provides

For a brief $\beta$, the compiler returns:

- a finite family $C_x$ of exactly qualifying native supports at each source state;
- a figure with an exact decoder for a selected support, or an explicitly labelled family of supports;
- a finite state of retained information sufficient for the promised continuing uses;
- all permitted next readings and all permitted native scripts, with their intermediate states, resource use and resulting native effects;
- certificates of ambiguity, missing information, failed authority, failed resources, failed frame conditions, or unavoidable future failure;
- a finite procedure for checking whether a deterministic renaming-respecting choice is possible.

The auxiliary record is tagged by the task and source state. Equality of two native identifiers never changes. The same set of identifiers under two different purposes need not have the same continuation rules.

## 2. Deriving the feature extension and recovering it

Let $P_x(S)$ be the native-use predicate compiled from the brief, for $S\subseteq U_x$, where $U_x$ is the set of currently eligible native identifiers. Define

$$
\begin{aligned}
C_x^{\mathrm{all}}&=\{S\subseteq U_x:P_x(S)\},\\
C_x^{\max}&=\{S\in C_x^{\mathrm{all}}:\nexists T\in C_x^{\mathrm{all}},\ S\subsetneq T\},\\
C_x^{\min}&=\{S\in C_x^{\mathrm{all}}:\nexists T\in C_x^{\mathrm{all}},\ T\subsetneq S\}.
\end{aligned}
$$

Use the family specified by the task's extremality requirement. Enumeration uses every subset, not a list of proposed feature kinds. Previously computed structural features can accelerate this calculation, but must be checked for soundness and completeness against these tests.

**Proposition 1 — exact derivation.** These formulas return every qualifying support and no other support.

**Proof.** Every finite subset is enumerated. The native tests exclude exactly the subsets violating a reading obligation. The extremality test excludes exactly the subsets with a qualifying strict improvement under the declared inclusion order. These are precisely the task clauses. ∎

For a general predicate, test all proper subsets or supersets. Testing only one-element changes requires an additional proof. Pairwise compatibility is downward closed, so any larger compatible extension supplies a one-element extension. Inconsistency of a set of constraints is upward closed, so any smaller inconsistent subset implies that some single-premise deletion remains inconsistent. Those facts justify the shorter tests for our two subjects.

### 2.1 An inspectable figure and reader

Draw native identifiers once as column headers. For each $S\in C_x$, draw a selectable row with entry

$$
I_x(S,u)=1\quad\Longleftrightarrow\quad u\in S.
$$

Selecting that row returns the native identifiers at its marked columns. For a drawn native graph, the row may additionally highlight those same vertex identifiers. The highlight is redundant evidence; the incidence row establishes the exact reading. In the equation example the marked columns link to the original indexed equations and an inconsistency certificate.

The renderer may order rows for legibility. Choosing the first row is not part of the semantics. An alternatives row decodes to an unordered set of supports, not to one support with several interchangeable names. The figures and standalone explorer implement these conventions.

**Proposition 2 — required native distinctions.** If membership of every native identifier is a promised question, distinct supports must remain distinguishable.

**Proof.** For $S\ne T$, choose $u\in S\mathbin{\triangle}T$. The native question “is $u$ selected?” has different answers. Thus an exact decoder cannot identify $S$ and $T$. At a fixed known source state with $k\ge1$ qualifying supports, an exact fixed-width selection code consequently needs at least $\lceil\log_2 k\rceil$ bits. Encoding the support's index attains this information bound; it says nothing about probe cost or visual quality. If $k=0$, no current support can be selected. ∎

### 2.2 When a quotient is legitimate

Let $d:W\to D$ decode auxiliary certificates to the required native denotations, and let $q:W\twoheadrightarrow Q$ be a proposed quotient.

**Proposition 3 — decoder factorization.** A decoder $\bar d:Q\to D$ satisfying $d=\bar d q$ exists exactly when

$$
q(w)=q(w')\ \Longrightarrow\ d(w)=d(w').
$$

**Proof.** Necessity follows by substitution. For sufficiency, define $\bar d(q(w))=d(w)$; the implication makes this independent of the chosen representative. ∎

Duplicate proofs of the same native support may therefore be identified when their future uses also agree. Two different triangles cannot be identified merely because both have three vertices. A quotient that loses exact denotation can instead decode to the family of denotations in its class, if a family reading is authorized. It cannot claim to recover a particular member.

## 3. What makes the selection reusable

Snapshot qualification establishes a reading. Reuse requires a further theorem about the promised future interactions.

Use full configurations

$$
c=(x,S,m,r),
$$

where $x$ is the native state, $S$ is the selected native support, $m$ records the task phase and every permitted retained datum relevant to future obligations, and $r$ records remaining resources. More generally the selection field is a finite tagged value: `Live S`, `Alternatives F`, or a task-permitted `Pending`, `Resolved`, `Cleared`, or `Ended` status. During a source-changing operation, the monitor can retain the starting support even when that support no longer qualifies in the intermediate source state. Such a record is labelled as a pending operation or a historical selection, not falsely displayed as a current qualifying feature.

### 3.1 Derive responses from traces

For a configuration $c$ and an allowed observed event or request $e$:

1. Apply the native external event, if any, using its actual native semantics.
2. Enumerate native-act sequences of length at most $B$, including the empty sequence for a reading response.
3. Replay each sequence. At every prefix, check the act's guard, authority, resource cost, and all required intermediate observations.
4. Enumerate qualifying supports at its endpoint, together with any expressly permitted family, ended, or pending statuses.
5. Run the continuing-use monitor on the whole trace and proposed reading. Keep exactly the accepted responses.

Call this computed family $\operatorname{Resp}(c,e)$. A response records its actual script, native trace and next configuration. Neither a feature-level transport nor an edit lifting operation is supplied.

For a pure source update, projection of accepted empty-script responses gives the continuation relation. For a source intervention, projection of accepted scripts gives the intervention's implementations. The map forgetting the auxiliary record and retaining $x$ is obtained after constructing the qualifying records; it is not an authored feature projection used to bypass their derivation.

The monitor's requirements still matter. “Keep this endpoint” is a native-use constraint. The formula selecting which new support meets that constraint is derived. An unspecified word such as “follow” does not supply that constraint. A native client may, for example, require a continued positive membership answer for its retained endpoint. That requirement does not prescribe which feature record supplies the answer. The compiler derives the eligible records and can find none or several.

A successful repair can leave $C_y=\varnothing$. Its accepted response is then explicitly `Resolved` or `Cleared`, rather than a fabricated new witness. An accidental loss is `Ended` only if the continuing-use contract permits termination. Adding this status to every contract would trivialize survival and is not allowed.

The stated class has perfect information and sequential responses: no unmodelled external change interleaves the primitive acts of a response. Intermediate states may still be observable. If an application allows external interleavings, insert environment turns between primitive acts and synthesize a response strategy in that expanded arena; a fixed-script replay alone does not prove correctness there.

### 3.2 Compose actual histories

For primitive events $a_1,\ldots,a_n$, compose their relations on **full configurations**. For example,

$$
R_{a_2a_1}(c,c'')\iff\exists c':R_{a_1}(c,c')\land R_{a_2}(c',c'').
$$

The empty history has the identity relation. Associativity follows from associativity of existential relational composition. Every intermediate native reading and retained datum belongs to the same history. This supplies coherent continuation on actual event histories.

It does not identify two histories merely because their native endpoints coincide. If the brief promises equality under a source equation between two paths, check the induced relations and required trace observations for that equation. State equality alone supplies no such proof.

A family of current possibilities updates by relational image, retaining task memory with each alternative. If a future question depends on which history led to a support, equal endpoint supports with different relevant memories cannot yet be merged. A command on an unresolved family needs either an implementation valid for every possible selected support, or an explicit choice or explicitly defined collective effect. A script valid for one member is insufficient.

### 3.3 All-future viability is stronger than one-step legality

Let $\mathrm{Safe}$ be the finite set of configurations whose current readings and monitor states satisfy the brief. Let $E(c)$ be the allowed next inputs. Put

$$
\begin{aligned}
W_0&=\mathrm{Safe},\\
W_{i+1}&=\{c\in W_i:\forall e\in E(c),\ \exists\rho\in\operatorname{Resp}(c,e),
\operatorname{next}(c,e,\rho)\in W_i\}.
\end{aligned}
$$

This descending sequence stabilizes because the configuration set is finite. Denote its limit by $W$. A required repair cannot be satisfied by repeatedly declining it: refusal or a family-only answer is an accepted response only for tasks whose contract permits that answer. Bounded response length and finite deadlines prevent infinite internal postponement.

**Theorem 4 — finite synthesis.** For the finite class in §1, with perfect information about the declared configurations and the sequential response semantics above, the construction terminates and derives:

1. every task-qualified native support;
2. every locally legal response within the declared bounds;
3. the greatest set $W$ from which all continuing obligations can be met against every allowed input;
4. every locally legal response whose successor remains in $W$.

A configuration outside $W$ has a finite obstruction to maintaining those obligations. This $W$ initially concerns unrestricted choices among legal responses. If deterministic renaming-respecting choice is required, apply the stabilizer restriction in §4.2; the unrestricted $W$ is not a proof of that stronger requirement. No unmentioned source act, authority, retained datum or feature operation is added.

**Proof.** Proposition 1 proves the first claim. The act alphabet, response bound, native states, supports and memory states are finite. Exhaustive replay proves soundness of each retained response. Conversely, every permitted response has an enumerated script and endpoint reading, and passes exactly those native and monitor checks, proving completeness of the local response family.

At the fixed point, for every allowed input there is a response leading back into $W$. Choosing one such response at each full configuration/input pair and iterating it meets the monitored obligations by induction on interaction length. An infinite interaction has no violating finite prefix; required responses finish within their declared deadlines.

If a state is removed at round $i+1$, some allowed input has no response into $W_i$. Every locally legal response therefore reaches a state removed earlier, or no legal response exists. Induction on removal rank gives a finite input strategy forcing failure. It applies to any strategy whose available memory is exactly that specified in the configuration. Thus no larger winning set exists. ∎

The theorem is relative to permitted memory. Forgetting a previously available asymmetry and then proving impossibility for the forgotten state does not prove impossibility for a reader allowed to retain it.

### 3.4 Determine which auxiliary distinctions survive

Keep the native state separate. Among auxiliary configurations over the same native state, begin with the partition determined by their required present observations, including exact membership, acceptance status, phase, control ownership, and the set of offered requests. An absent request and an offered request with no legal response are different. Repeatedly split a block whenever two states have different sets of successor blocks under an observable action label. Equivalently, make an explicit turn-based expansion with an environment edge $c\to(c,e)$ for every offered request, and mark a response node with no legal reply as losing.

The finite process returns the coarsest strong bisimulation refining the present-observation partition. It preserves exact decoding, action availability and possible next readings by induction on transition length. It preserves the finite safety game by induction on the fixed-point approximants: equivalent states offer the same requests, and their successor classes meet an invariant approximant in exactly the same cases. If a split occurs, the differing observable label and an earlier distinguishing test produce a finite experiment distinguishing the states. These experiments may test possible responses, rather than only a single fixed trace.

This is a precise quotient for ordinary labelled safety behavior. It is not a claim that ordinary trace equivalence always preserves interactive choices. To preserve the stronger deterministic-equivariance requirement, keep the retained symmetry-breaking data unquotiented and perform the stabilizer tests on full configurations; ordinary bisimulation alone need not preserve them. The native state and native equality are never quotiented. In particular, exact support membership prevents merging different native supports even if all their current Boolean task answers agree.

### 3.5 The licenses are distinct conclusions

| Computed fact | What the reader may claim |
|---|---|
| $S\in C_x$ and the exact decoder succeeds | This native support is warranted for the current reading. |
| The full configuration belongs to $W$ | The declared continuing-use obligations can be met throughout the modelled interactions, with the declared memory and resources. |
| All lawful continuation responses have the same native support | The next native reading is determined; scripts or retained histories may still differ. |
| Several native supports remain | Display their actual family; a particular member needs a permitted selection rule or additional datum. |
| No live successor meets a required continuation | Retain only an explicitly historical reading or report the selection ended; do not claim a current continuation. |
| No authorized script realizes the requested native effect | That intervention is unavailable under the given acts, authority, resources and frame. Reading the feature may still be useful. |
| The intended native effect is unspecified | Report the differing effect interpretations or obtain the missing condition; do not treat script enumeration as authorization to choose an interpretation. |

A feature's intervention capability is guarded by the current source state and contract. One successful script does not license the same gesture on every support of the derived kind. Conversely, a successful repair may intentionally eliminate every current witness without violating the repair task.

## 4. When a choice needs additional information

### 4.1 Missing purpose has an exact obstruction

Let $I$ be the information supplied to the designer, and let $\Theta(I)$ be its consistent completions by still-unspecified intentions. Write $A_\theta$ for the acceptable outputs or actual executions under completion $\theta$.

**Theorem 5 — information criterion.** A single answer justified by $I$ for every consistent completion exists exactly when

$$
\bigcap_{\theta\in\Theta(I)}A_\theta\ne\varnothing.
$$

**Proof.** A procedure receiving only $I$ must return the same answer for indistinguishable completions. That answer must belong to each $A_\theta$. Conversely, an element of the intersection is a universally acceptable answer. ∎

This is a semantic criterion, not a claim that arbitrary completion sets are computable. It is effective for a finite explicitly represented ambiguity. It tests dependence on missing intention; it does not by itself establish a renaming-respecting implementation of a choice. Section 4.2 supplies that additional condition.

For a finite family of read-only observations that can all be jointly obtained within the declared resources, partition completions by equality of all observation answers. A finite observation procedure can settle the decision exactly when every resulting class has a nonempty intersection of acceptable answers. Necessity follows because no observation transcript separates two members of the same class. Sufficiency follows by taking all observations and choosing an answer in the resulting intersection. Individual attainability does not imply joint affordability: two binary observations can distinguish four cases together while a one-observation budget cannot. General costly or state-changing observation procedures require their actual decision tree or finite game.

Some ambiguities concern native facts and can be resolved by inspection. Different intentions for “remove this group” can have identical answers to every observation of the graph. More graph inspection cannot distinguish those intentions. Clarifying the intended native postcondition can.

### 4.2 Symmetry has a separate exact obstruction

Let a finite renaming group $G$ act on full decision data $b$, including retained anchors, history data, requests, authority and resources. Let $A_b$ be the admissible alternatives, with $gA_b=A_{gb}$. Put $G_b=\{g:gb=b\}$.

**Theorem 6 — deterministic equivariance.** A renaming-respecting deterministic selector exists on the decision-data orbits exactly when every $G_b$ fixes an element of $A_b$.

**Proof.** If $f$ is equivariant and $g\in G_b$, then $gf(b)=f(gb)=f(b)$. Conversely, choose one representative $b$ of each orbit and one $a_b\in A_b$ fixed by $G_b$. Define $f(gb)=ga_b$. If $gb=hb$, then $h^{-1}g\in G_b$, so $ga_b=ha_b$. Thus the definition is independent of the representative transport and is equivariant. ∎

Existence of such a selector does not mean the brief uniquely determines it. Several fixed alternatives still permit several selectors. Returning the complete admissible family is equivariant without choosing a member.

For all-future deterministic equivariance, use the fixed-point construction of §3.3 but retain only responses fixed by $G_{(c,e)}$. The sets at every stage are invariant. The necessity direction of Theorem 6 applies at each decision; its orbit construction supplies a globally equivariant strategy at the fixed point. If the actual primitive order is observable, the response in this test is the **whole ordered script**, not merely its final state.

Native identifiers remain distinct throughout. Relabelling a graph and its answer is different from identifying its vertices up to isomorphism.

## 5. The complete-graph control

### 5.1 Derive the selectable kind

The source is a finite simple graph $G=(V,E)$. Its existing kinds are vertices and unordered edges. The task says:

- at least one participant is selected;
- every two distinct selected participants are joined by a native edge;
- no further native vertex can be added while preserving that property;
- readers can recover every selected native vertex.

The first two clauses compile to

$$
P_G(S)\iff S\ne\varnothing\land\binom S2\subseteq E.
$$

The third supplies inclusion maximality. Thus $C_G$ is exactly the family of nonempty maximal cliques. Its overlapping memberships are explicit; it is not a partition of $V$.

For $K_4$ on $u,v,w,z$, $C_G=\{\{u,v,w,z\}\}$. After deleting the unordered edge $uv$,

$$
C_{G-uv}=\{A,B\},\qquad
A=\{u,w,z\},\quad B=\{v,w,z\}.
$$

**Proof.** A clique cannot use both $u$ and $v$. A maximal clique must use one of them, since a subset of $\{w,z\}$ can be enlarged. It must also use both $w,z$, since each is adjacent to every other available vertex. These give exactly $A,B$. ∎

![The native graph and exact support incidence after deleting uv.](Q178-clique.png)

### 5.2 Derive continuation from a declared use

For this trial the continuing use is: “continue with a currently maximal mutually compatible group drawn from the previously selected participants; if a participant was pinned for this purpose, keep it.” These clauses are additional task information, not facts implied by the word “clique.” They derive

$$
R_e(S,T)\iff T\in C_{G'}\land T\subseteq S\land H\subseteq T,
$$

where $H$ is the set of pinned previous members and $G'$ is the actual updated graph.

| Full decision data | Exact eligible family | Consequence |
|---|---|---|
| Old $K_4$ support; unordered deletion $uv$; no pin | $\{A,B\}$ | A family reading is justified; no equivariant deterministic member exists. |
| Same data; keep $u$ | $\{A\}$ | Recover $u,w,z$. |
| Same data; keep $w$ | $\{A,B\}$ | Ambiguity remains. |
| Merely record $u$, with no keep-$u$ purpose | Potentially both | Asymmetry permits choice but does not determine the intended one. |

The transposition $u\leftrightarrow v$ fixes the first decision data and exchanges $A,B$. It also fixes the keep-$w$ data. Theorem 6 proves both impossibilities. A keep-$u$ constraint excludes $B$.

If the next source act deletes $uw$, the two possible histories are

$$
\begin{aligned}
\{u,v,w,z\}&\longmapsto\{u,w,z\}\longmapsto\{u,z\},\\
\{u,v,w,z\}&\longmapsto\{v,w,z\}\longmapsto\{v,w,z\}.
\end{aligned}
$$

The keep-$u$ use permits only the first. Recomputing all maximal cliques without retaining the previous selection would not establish either history.

### 5.3 Three readings of “remove the selected clique”

These completions agree on the graph, the selected support, all current native observations, and the available primitive source interface. They disagree on required outcomes.

| Intended effect | Required native change | Result with edge-deletion-only authority |
|---|---|---|
| Remove its member vertices | Delete native identifiers in $S$, with their incidences | Impossible: every native act preserves $V$. |
| Erase its internal edges | Delete exactly $E\cap\binom S2$ | Implementable exactly when the required edge deletions are authorized, affordable, and satisfy the frame and intermediate-use conditions. |
| Make the selected group cease to be complete | Delete at least one of its internal edges | Multiple source outcomes can satisfy this weaker effect. For a singleton, edge deletion cannot achieve it. |
| Forget the selection highlight | Clear the auxiliary selection; leave the native state unchanged | A view-state operation, when authorized; not deletion of a native clique. |

The first, second and fourth postconditions are incompatible. Theorem 5 prevents deriving one from the unspecified word “remove.” A useful clarification is: **which native identifiers or relations must disappear, and which other readings must remain valid?**

For an exact internal-edge erasure, let $D=E\cap\binom S2$. Here `delete e` is defined only when $e$ is present. With unit costs, constant authority and no additional guard or prefix restriction, the effect is realizable with budget $B$ exactly when $D$ is authorized and $|D|\le B$. Every realizing sequence deletes each edge of $D$ exactly once and no other edge. Necessity follows because deletion cannot recreate an edge; sufficiency follows by replaying any permutation of $D$. The final graph is $(V,E\setminus D)$.

This proves an implementation, not a new primitive. All intermediate states remain native states. If observers can inspect each deletion, the implementation cannot promise an atomic all-at-once change. For the whole $K_4$, six acts are required and there are $6!=720$ schedules. No ordered schedule is fixed by all permutations of its four vertices, because its first edge would have to be fixed. A unique symmetric final effect is therefore compatible with a noncanonical observable execution order. A reader-chosen order, an authorized scheduling rule, or a genuinely available transaction boundary resolves the appropriate problem; none is silently supplied.

### 5.4 Overlap and outside uses

Select $A=\{u,w,z\}$ after deleting $uv$. Erasing its internal edges requires deleting $uw,uz,wz$. There are six orders when no prefix condition distinguishes them.

If another continuing use requires $B=\{v,w,z\}$ to remain a clique, $wz$ must remain. Full internal-edge erasure is then impossible. The weaker effect “make $A$ cease to be complete while keeping $B$ complete” has exactly two one-act implementations: delete $uw$, or delete $uz$. They leave different native edges, so a reader requesting one exact native outcome still needs a choice.

Preserving edges outside $\binom S2$ does not prove preservation of all uses involving outside vertices. In the path $x-u-v-y$, deleting the internal edge of selected $\{u,v\}$ leaves the other edges unchanged but destroys reachability from $x$ to $y$. Since further deletions cannot restore a path, a reachability-preserving dissolution has no edge-deletion implementation. Frame conditions must name the actual outside uses.

### 5.5 Global maximality can end the selection

Take

$$
V=\{u,v,w,x,y\},\quad
E=\{uv,uw,vw,ux,wx,vy,wy\},\quad S=\{u,v,w\}.
$$

The selected $S$ is globally maximal. After deleting $uv$, the maximal cliques are $\{u,w,x\}$ and $\{v,w,y\}$. Neither is a subset of $S$, so the declared no-new-participants continuation has no successor.

Subsequently delete $ux$, then $vy$. At the final source state, $\{u,w\}$ and $\{v,w\}$ are globally maximal subsets of the original $S$. Nevertheless the actual composed continuation remains empty: it already failed at the first change. Direct endpoint recomputation would improperly resurrect the selection.

A new selection can now be made. Alternatively, a different brief could authorize suspending a historical support, or permit new participants. Each produces a different lawful interface. Merely calling all three policies “follow the clique” conceals the consequential choice.

![Current supports can reappear after a selection has ended.](Q178-history.png)

## 6. A different source: indexed equations over $\mathbb F_2$

### 6.1 Derive the useful witness from its task

The native state is a finite set of indexed rows $i:(a_i\cdot x=b_i)$, with coefficients and right-hand sides in $\mathbb F_2$. Row identifiers are distinct native records. Equal coefficient/right-hand-side data at two identifiers do not make those identifiers equal.

The reading task says:

- display indexed equations sufficient to rule out every native assignment;
- no proper displayed selection should still rule out every assignment;
- recover the actual native premises and verify the explanation.

The native test is

$$
P_M(S)\iff\nexists x\in\mathbb F_2^d\ \forall i\in S:\ a_i\cdot x=b_i.
$$

Apply the same support construction with inclusion minimality. The result is exactly the family $C_M$ of minimal inconsistent native row sets. No inconsistent-core feature kind or proof-object projection was given. The finite assignment domain determines the test directly; Gaussian elimination is an alternative implementation of that native test.

Initially use:

| Native row | Equation |
|---|---|
| $a$ | $x=0$ |
| $b$ | $x=1$ |
| $c$ | $y=0$ |
| $d$ | $z=0$ |
| $e$ | $y+z=0$ |

The unique minimal inconsistent set is $\{a,b\}$. The rows $c,d,e$ are mutually consistent, and either value of $x$ satisfies whichever one of $a,b$ is present. This proves uniqueness.

Now a native act replaces the fields of row $b$ by $x+y=1$, retaining its row identifier. The new family is

$$
C_1=\{a,b,c\},\qquad C_2=\{a,b,d,e\}.
$$

**Proof of completeness and minimality.** Without $a$, choose $x$ to satisfy $b$; without $b$, take $x=y=z=0$. Thus every inconsistent subset requires $a,b$. Together they require $x=0,y=1$. The other rows force the contradictory condition $y=0$ exactly when $c$ is present, or both $d,e$ are present. The two stated supports are therefore precisely the minimal inconsistent ones. In each, XOR of all rows is $0=1$. Deleting any one of its rows makes it satisfiable. ∎

Both qualify under inclusion minimality, although their sizes are three and four. Choosing the shorter explanation requires an added size objective.

![Indexed equations, the two exact explanations, and competing native repairs.](Q178-equations.png)

### 6.2 Continue the explanation

Declare this continuing use: “continue an irredundant contradiction explanation involving every originally selected row identifier that is still live; additional premises may be used.” Store that initial set as $H$ in the task memory. For current explanation $S$ and a new source $M'$, it derives

$$
R((M,S,H),(M',T,H))\iff T\in C_{M'}\land(H\cap U_{M'})\subseteq T.
$$

The set $H$ changes only on an explicit fresh selection; additional premises used by a later explanation need not become permanent anchors. An ended session is not revived by this formula: it applies to live sessions, with the ended-status rule handled by the monitor. This differs from the graph trial's no-new-participants purpose. The uniform method is the compilation and validation of native-use constraints; it does not impose one support-inclusion direction on every subject.

Both $C_1,C_2$ continue $\{a,b\}$. Retaining either $a$ or $b$ supplies no further discrimination. Choosing an explanation using $c$ makes $C_1$ unique. Since $c$ was not a member of the old selected support, that choice is a **new condition**, unless $c$ was independently retained as native task context. It must not be presented as information already inherent in the old selection.

### 6.3 Derive repairs without an edit menu

Native authority now permits deleting one indexed equation per act. The intended effect is: “make the full remaining equation system satisfiable.” The compiler derives the permissible deletion sequences from this native effect. Destroying one selected explanation does not suffice: after deleting $c$, the explanation $C_2$ still applies.

**Theorem 7 — exact deletion licenses for finite constraints.** Let $M$ be any finite set of indexed constraints with the usual semantics that an assignment satisfies a set exactly when it satisfies every member. Let $C_M$ be its inclusion-minimal inconsistent subsets. Deleting $D\subseteq M$ makes the remaining system satisfiable exactly when

$$
\forall C\in C_M:\quad D\cap C\ne\varnothing.
$$

**Proof.** If a core $C$ is disjoint from $D$, it remains an inconsistent subset of the remaining system. Conversely, if the remaining system is inconsistent, finiteness gives an inclusion-minimal inconsistent subset $C\subseteq M\setminus D$. That $C$ is also a minimal inconsistent subset of the original system, contradicting the displayed condition. ∎

Thus repair synthesis becomes a constrained hitting-set problem **derived from the native effect and the already derived explanations**. Authorization excludes protected row identifiers; budgets bound deletion cost; prefix conditions are checked on actual intermediate row sets. The hitting-set test establishes the endpoint effect. It does not replace checks of those additional conditions.

| Authority and budget after the row replacement | Derived repairs | Native consequence |
|---|---|---|
| Protect $a$; at most one deletion | Delete $b$ | Remaining system has model $000$. |
| Protect $a,b$; at most one deletion | None | One must hit both $\{c\}$ and $\{d,e\}$ after excluding protected rows. |
| Protect $a,b$; at most two deletions | Delete $\{c,d\}$, or $\{c,e\}$ | Resulting unique models are $011$ and $010$, respectively. |
| Also keep native row $d:z=0$ available | Delete $\{c,e\}$ only | The surviving rows $a,b,d$ have unique model $010$. |

Here a bit triple is ordered $x,y,z$. The keep-$d$ condition expresses an outside native use of that row. It is not inferred from entailments of the initial inconsistent system. The explorer additionally demonstrates the distinct semantic condition “every final satisfying assignment has $z=0$.” It selects the same repair on this input, but is evaluated on assignments and is not asserted equivalent to retaining a row on arbitrary inputs.

With $a,b$ protected, budget two and no additional intermediate restriction, the four legal scripts are

$$
(c,d),\quad(d,c),\quad(c,e),\quad(e,c).
$$

They have two distinct final native states. Requiring row $d$ to remain leaves the last two orders. A unique final repair set need not determine one observable order of primitive acts.

For the chosen script $(c,e)$, the actual row sets are

$$
\{a,b,c,d,e\}\xrightarrow{\mathrm{delete}\ c}
\{a,b,d,e\}\xrightarrow{\mathrm{delete}\ e}
\{a,b,d\}.
$$

The intermediate system is still inconsistent. The operation must not report completion after its first act. Each act is authorized, costs one unit, leaves $a,b,d$ intact, and the final assignment $010$ verifies the intended effect. These statements are checked by native replay in the supplied program.

### 6.4 Native equality cannot be replaced by semantic equality

Use distinct native rows $p:x=0$, $q:x=0$, and $r:x=1$. The task derives two supports $\{p,r\}$ and $\{q,r\}$. Their equations have the same content after substituting $p$ for $q$, but native membership and deletion distinguish them. Deleting $p$ leaves $\{q,r\}$ inconsistent. Quotienting $p,q$ by equal equation data would change source semantics and invalidate repair reasoning.

## 7. An unfamiliar instance and a reader procedure

The reader need not know the feature's mathematical name.

1. Identify native IDs and the stated reading task.
2. Inspect a support row and recover its marked native IDs.
3. Check its native-use certificate and extremality certificate.
4. After a native change, compute current qualifying supports and apply the stated continuing-use constraints to the previous full selection state.
5. If the result is a family, inspect or explicitly choose a member when the task requires one. If it is empty, report that the promised continuation ended.
6. Before acting, inspect a native postcondition, frame and actual primitive sequence. Replay that sequence against current authority and resources. Recompute the figure from its resulting native state.

For a changed graph input take vertices $1,2,3,4,5$ and edges

$$
12,13,23,24,34,45.
$$

The compiler derives supports $\{1,2,3\}$, $\{2,3,4\}$, and $\{4,5\}$. Select $\{1,2,3\}$.

Deleting $23$ gives globally maximal supports $\{1,2\},\{1,3\},\{2,4\},\{3,4\},\{4,5\}$. The no-new-participants continuation has alternatives $\{1,2\},\{1,3\}$. Keeping $1$ does not choose; keeping $2$ selects $\{1,2\}$.

From the original input, instead delete $12$. Current maximal supports are $\{1,3\},\{2,3,4\},\{4,5\}$. The sole no-new-participants continuation is $\{1,3\}$. Requiring $2$ leaves none. The pair $\{2,3\}$ is compatible but cannot pass the task's global maximality test because $4$ extends it. This distinguishes the task from finding maximal subsets only within the old selection.

The explorer accepts changed finite graph and equation inputs, renders every qualifying support, and executes selected, previewed native scripts. It uses no feature names in the generic support enumeration. The source-specific adapters implement the native pairwise and assignment tests. Its displayed order is only a reading order.

## 8. Comparison with the preceding results and related constructions

| Construction | What it establishes | What it does not establish by itself |
|---|---|---|
| Ordinary structural extraction | Which substructures satisfy a chosen native predicate | Why that predicate answers a promised use; cross-change selection; source intervention authority |
| Quotient or witness synthesis | Auxiliary witnesses or classes sufficient for stated current answers | Exact native recovery after a lossy quotient; preservation of future distinctions and choices |
| Naturality or symmetry checking | Whether a supplied correspondence respects renaming; obstructions to a particular selector | Which task-derived correspondence to use; which missing purpose is intended |
| Edit lifting along a supplied projection | Which native changes realize an already specified view change | Which selectable kind and projection to introduce; the native meaning of an unspecified gesture |
| Present construction | Qualifying supports from native task tests, recovery, task-compiled continuation, actual native-script licenses, future viability, and choice obstructions | An intended semantics absent from the brief; automatic human visual effectiveness; unrestricted synthesis for arbitrary infinite native programs |

[Q120](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q120.md) derives task witnesses within supplied record languages, reader programs and tariffs, and explicitly separates current witness meaning from identity across subjects. Here the finite support language is declared once, while native-use obligations determine its qualifying extension; continuation and edit licenses are further outputs.

[Q118](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q118.md) starts with an atlas of source rows, target fibres and edit ports, retains a witness through the whole script, and proves the stabilizer obstruction. This report uses that same necessary distinction between complete histories and endpoint possibilities, but derives qualifying supports and response scripts before there is a feature projection or edit menu.

[Q145](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q145.md) obtains readers under given constructor laws and construction histories, and distinguishes those promises from a merely similar endpoint. Here the native-use monitor and retained data serve as explicit premises; their consequences are not attributed to the endpoint alone.

The intervention question is related to the view-update problem studied by Foster, Greenwald, Moore, Pierce and Schmitt: their lenses specify a forward view and a putback using the original source. The synthesis here must first determine the task-qualified feature and intended native effect; lens laws cannot determine an omitted intention. The finite viability calculation is also a safety-control construction of the kind underlying supervisory control. Neither connection supplies the missing task semantics. See the primary sources in §11.

## 9. Limits that are settled, rather than left as promises

### 9.1 A finite procedure, not an efficiency claim

For $n$ eligible native identifiers there are $2^n$ candidate supports. The supplied implementation tests at most $4^n$ ordered pairs for inclusion after computing the native predicates. A comparable-pair enumerator can reduce the candidates to $3^n$: each identifier belongs to the smaller set, the difference, or neither. With at most $a$ available native act labels and response bound $B$, there are at most $\sum_{i=0}^{B}a^i$ words to replay per decision. A finite configuration set of size $N$ permits at most $N$ strict deletion rounds in the viability calculation. These bounds prove termination; they do not claim a practical general-purpose optimum.

The examples admit useful structural improvements: graph enumeration can exploit clique search; native linear consistency can use elimination; Theorem 7 turns repair into hitting-set enumeration. Those improvements are independently checkable against the generic finite specification.

### 9.2 Why an unrestricted total solver is impossible

Suppose native states are configurations of an arbitrary program, with one authorized primitive act simulating one program step. Ask for a finite script reaching a halting configuration. Such a script exists exactly when the program halts. A total sound-and-complete intervention solver on these briefs would decide halting. The usual diagonal contradiction applies: a program that loops exactly when a putative decider says it halts cannot be correctly classified on its own code. Thus some effective restriction is necessary; finiteness supplies one. This does not rule out separately proved decidable infinite classes.

### 9.3 No claim of one universally preferred ontology

Two completions can agree on every supplied native fact and disagree on task extremality, continuation purpose or intervention effect. Theorems 5 and 6 resolve when an answer is not determined. A family, an explicitly added datum, or a request for the missing native effect is then the mathematically correct output. Claiming one canonical selectable kind in that situation would contradict the stated controls.

## 10. Reproduction and scope of verification

The standalone standard-library program is `q178_verify.py`. Run:

```sh
python3 q178_verify.py
```

It writes `verification.json` with native inputs, exact support families, retained-anchor cases, full example histories, equation certificates, and actual primitive scripts. `Q178-explorer.html` is a self-contained reader and source-state simulator; it needs no server or external packages. `make_figures.py` regenerates the static figures with Matplotlib. The reproduction archive includes these files and this report.

The verification separates the generic support enumeration from a graph-specific clique oracle and separates model enumeration from Gaussian elimination. It checks the hitting-set characterization against actual native models, and the plan enumerator against a separately enumerated family of authorized deletion sets and their orders. It also implements the finite safety kernel and an observation- and request-preserving bisimulation calculation, checking them against independent policy and equivalence-partition enumeration. The finite checks support implementation correctness; Propositions 1–3 and Theorems 4–7 establish the general statements within their scopes. Exact executed counts appear in `verification.json`.

The mathematical game and quotient construction covers finite monitors; the interactive demonstration implements the explicit support/continuation/deletion contracts described in the two trials. It does not infer an unspecified natural-language intention or certify a human usability metric.

Executed verification counts:

| Independent check | Count |
|---|---:|
| Graphs on at most four vertices | 76 |
| Native support-membership readings | 1,099 |
| Graph relabellings | 1,590 |
| Edge-deletion and retained-anchor continuation cases | 2,470 |
| Two-variable equation systems with at most three indexed rows | 585 |
| Model enumeration versus Gaussian elimination | 4,369 |
| Native consistency versus the hitting-set condition | 4,369 |
| Authority-and-budget planner cases | 17,185 |
| Accepted primitive scripts independently replayed | 34,089 |
| Two-state safety games versus independent policy enumeration | 2,500 |
| Two-state bisimulation tables versus direct partition checks | 2,500 |
| Malformed native inputs rejected | 9 |

In addition, every one of the 720 whole-$K_4$ erasure schedules was replayed; a five-act budget admits none. These schedules are recorded separately from the 34,089 general script checks. The HTML's current source is exercised by a portable Node engine checker and a DOM-event harness. Static figures were visually inspected. A full browser-rendering check was unavailable, so the HTML verification does not claim one.

## 11. Sources

- Anthony Hart, [Q120, “Which auxiliary objects does a task warrant drawing?”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q120.md), repository revision `1595e0a`.
- Anthony Hart, [Q118, “Linked views for a witness and its projection”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q118.md), same revision.
- Anthony Hart, [Q145, “Which item remains the partner after labels merge?”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q145.md), same revision.
- J. Nathan Foster, Michael B. Greenwald, Jonathan T. Moore, Benjamin C. Pierce and Alan Schmitt, [“Combinators for Bidirectional Tree Transformations: A Linguistic Approach to the View-Update Problem”](https://www.cis.upenn.edu/~bcpierce/papers/lenses-toplas-final.pdf), author manuscript of the TOPLAS paper; [DOI](https://doi.org/10.1145/1232420.1232424).
- P. J. Ramadge and W. M. Wonham, [“Supervisory Control of a Class of Discrete Event Processes”](https://www.me.psu.edu/ray/me597DESandSymbolicDyn/ramadgeWonhamJan1987.pdf), *SIAM Journal on Control and Optimization* 25(1), 1987, pp. 206–230; [DOI](https://doi.org/10.1137/0325013).

## 12. Closure of the requested issues

| Requested issue | Resolution |
|---|---|
| Derive a consequential feature without a feature catalogue | Native-use predicates over all finite supports; exact extension theorem; maximal compatibility and minimal inconsistency derived independently |
| Recover a particular native feature or actual alternatives | Exact incidence decoder; native-distinction and quotient-factorization proofs; explicit family semantics |
| Derive continuation without a supplied feature transport | Native-trace monitor compilation; full-history composition; greatest viable response family |
| Decide when additional data are necessary | Information-intersection and stabilizer criteria; endpoint versus shared-vertex anchor tests; explicit effect clarifications |
| Preserve ordinary native semantics | Exact native IDs and acts; auxiliary-only quotient; equal-equation/distinct-row counterexample |
| Propagate actual edits | Native sequence enumeration and replay; internal-edge deletion proof; derived hitting-set repair theorem |
| Account for outside uses, costs and authority | Prefix/frame checks; overlap and reachability obstructions; protected-row and budget trials |
| Handle conflicting legal lifts | Return distinct scripts/effects; keep trace distinctions; disclose choices and preferences; no arbitrary execution from a family |
| Avoid unqualified identity after all changes | Partial/branching history semantics; explicit ended status; no-resurrection counterexample |
| Transfer and let a reader work on unfamiliar input | One support-and-trace construction; graph and equation adapters; changed-input traces; complete runnable explorer and verifier |

The construction is complete for the stated finite class. Where the brief withholds a consequential intention, the impossibility result and the exact additional datum settle that branch of the request; it is not silently filled by an author's preference.
