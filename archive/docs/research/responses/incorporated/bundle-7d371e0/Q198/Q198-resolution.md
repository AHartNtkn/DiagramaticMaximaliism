# Q198 — Deriving what persists, and drawing its warranted continuation

## Result

The construction has three stages. First, derive the currently selectable units by trying to distinguish native states using the experiments permitted by the stated use. Second, apply each native change to the selected native states before taking the new observational quotient. Third, draw the resulting incidence data, keeping simultaneous descendants separate from mutually exclusive histories.

This order matters. A current observational class is not a persistent name. A class-to-class relation is not sufficient memory through a merge. A union of possible correspondences does not distinguish a split from ignorance.

The result below is a terminating construction for finite native action systems, with an exact criterion for each displayed assertion. It derives the units, their experiment descriptions, their comparisons, the information that an updater must retain, and whether the specified additional observations can resolve an ambiguity. The square-root diagnostic is checked separately from its native equation. Neither a feature correspondence nor a graphical dictionary is an input.

The deliverables are this report, an interactive reader, a native-input compiler, an observation planner, executable verification programs, and a static figure. The reader constructs its first figure before a selection is made. A reader may then choose any derived class and enter new native operations or edits. The correctness theorem quantifies over every such choice and every finite admissible sequence.

## 1. The input and the choices that mathematics cannot silently make

### 1.1 Native input

For the finite construction, a source is

\[
M=(S,A,\delta,o),
\qquad
\delta_a:S\to S,\quad o:S\to O,
\]

where the finite state set, native operation tables, and exact output values are specified. An instance may be supplied as tables or by a program whose finite state space can be enumerated. That enumeration is charged as part of construction.

The use supplies the experiments whose answers matter. Two supported examples are:

* **Current output:** read \(o(s)\).
* **Response behavior:** predict \(o(\delta_w(s))\) for every finite word \(w\) over a specified subset of the native operation symbols.

These are native questions. They do not specify the desired equivalence classes, coordinates, marks, or class correspondences. Other finite experiment protocols can be compiled by taking a product with their finite protocol state and exposing an output only at a permitted read or terminal state. Other prefixes receive a common no-result symbol. For example, if the only permitted test is one operation followed by a read, unequal starting outputs must not themselves distinguish states. The monitor also encodes legal commands and the stated failure observations. An undefined native operation requires its actual failure semantics; it is not silently treated as an identity.

The update language is separate from the experiment language. It can execute a native operation, edit a native law, rename a presentation, or delete explicitly identified native states while specifying how remaining transitions are repaired. An operation that is unavailable as a test can still be an allowed update. The distinction is consequential in §7.

Native state identifiers are legitimate input in the discrete examples. They denote the same state under a law edit. Under a rename, the supplied bijection states which new identifier denotes each old state. The inferred behavioral classes are not supplied.

### 1.2 Evidence for the kind of change

| Evidence | Warranted interpretation |
|---|---|
| A declared presentation rename \(\rho\), with the tables transformed by conjugation | The identifiers changed; native behavior and selection membership are transported by \(\rho\). |
| A recorded execution of operation \(a\) | The selected state changes by the native law \(\delta_a\), even if the machine's description is unchanged. |
| An edit record, such as replacing one entry of \(\delta_a\) | The law changes. Native identities persist, but the derived behavioral classes may change. |
| An admissible path or event word | Compose its native effects, retaining distinctions that the use can expose. |
| Endpoint descriptions alone | Retain every admissible history consistent with those endpoints; do not infer a path from the finished images. |

An isomorphism between endpoint tables does not by itself prove that the intervening event was merely a change of presentation. The same permutation can describe a relabeling or the physical execution of a permutation. The native event semantics distinguishes them.

### 1.3 Selecting a class does not determine the selection policy

Let \(C\) be a currently displayed class. Four precise uses are possible.

| Policy | What is selected | What the reader can subsequently ask |
|---|---|---|
| Follow its members | The set \(C\) of native states | Where do exactly these states go, and how are their images distributed among the new classes? |
| Follow one unknown member | One actual state of \(C\), with its identity unobserved | Which single continuation is possible under each compatible history? |
| Follow its response behavior | The function \(w\mapsto o(\delta_w(c))\), \(c\in C\) | Which current states still realize that same function? |
| Select the whole current class again | A new selection after an update | Which states belong to the class now, including newly admitted members? |

The construction supports these as different queries. It does not resolve their difference with an unstated naming convention. The first two are implemented by the sequence compiler; equality of response behaviors is computed by a separate native comparison routine. The reader offers all three persistent selection policies and an explicit operation for selecting whole current classes again.

## 2. Discover the graphical units

Fix the current native law and the allowed test alphabet \(B\subseteq A\). Start with equality of the current output:

\[
P_0=\ker o.
\]

Repeatedly refine:

\[
P_{k+1}
=
\ker\left[
s\longmapsto
\left(o(s),([\delta_b(s)]_{P_k})_{b\in B}\right)
\right].
\tag{1}
\]

This is an explicit proposal procedure. An existing identification is challenged by a permitted native operation. When the two operation results have already been separated by experiment \(w\), the new experiment \(bw\) separates their predecessors. Thus every new graphical distinction has a native counterexample to the proposed identification it replaces.

### Theorem 1 — Exact current units

The fixed point of (1) is

\[
s\equiv_M t
\iff
\forall w\in B^*,
\quad o(\delta_w(s))=o(\delta_w(t)).
\tag{2}
\]

For \(n=|S|\ge1\), there are at most \(n-1\) strict refinements. Each inequivalent pair has a distinguishing word of length at most \(n-1\). The empty native state set has an empty partition and needs no refinement.

**Proof.** By induction, equality in \(P_k\) means equality of every experiment of length at most \(k\). The induction step follows by separating the empty word from a nonempty word \(bw\). At a fixed point the equivalence is preserved by every allowed operation. Induction on arbitrary word length then proves (2). Conversely, agreement on every word implies agreement at every finite refinement. Each strict refinement increases the number of classes, which cannot exceed \(n\). Retaining the experiments that justified the refinements gives the word-length bound. ∎

**Minimality for this use.** Suppose an indivisible selectable mark must provide one exact answer for every allowed experiment. Two states with different experiment results cannot denote that same mark. Equation (2) is therefore the coarsest valid partition into such marks. A depiction may retain finer distinctions, but it cannot identify additional states and still meet this particular reading promise.

For current-output use, take \(B=\varnothing\); no refinement beyond \(P_0\) is warranted. For response-behavior use, the derived classes carry well-defined quotient operations

\[
[s]\xrightarrow{b}[\delta_b(s)].
\]

This established automaton-minimization argument is the computational ingredient, not a claim of historical novelty. The additional construction concerns comparisons across changed laws and preservation of selections through those comparisons. See Cornell's native-state distinguishability derivation [R4].

### Test words are part of the visible meaning

A finite set of recorded distinguishing words describes all the classes. Each word is a column heading; the class's result on that experiment is its entry. A displayed bitstring without its test headings is insufficient.

When comparing response signatures across two laws, use a common set of labelled tests. A safe construction computes distinguishing words on their disjoint union. Alternatively retain the original test columns and append the newly required tests, reevaluating both native laws; include cross-law distinguishing tests if equality of response functions is being decided. Merely comparing two independently minimized, unlabelled signature strings is invalid. Native incidence comparisons can instead use separately labelled class descriptions, since their evidence is the native state map.

The implementation returns the actual words, results, class memberships and quotient-operation tables. It never accepts a field specifying which old feature should match which new feature.

## 3. Derive continuation from the native change

### 3.1 Known native change

Let \(P\) and \(Q\) be the independently derived old and new partitions. Suppose a known native event has partial state map

\[
f:S\rightharpoonup S'.
\]

An undefined value denotes the explicitly specified disappearance of that state. For a native execution, \(f\) is its operation table. For a law edit, \(f=\mathrm{id}\). For a rename, \(f=\rho\). These maps come from the native operation, not from a matching of graphical features.

Compute

\[
S_{CD}=\{s\in C:f(s)\in D\},
\qquad C\in P,\ D\in Q.
\tag{3}
\]

Also compute the deleted subset \(C\setminus\operatorname{dom}f\) and any new states with no predecessor. The finite compiler does not implement births; the same definition makes their treatment explicit when the native language provides them.

An entry of the comparison matrix is the exact set \(S_{CD}\), or its cardinality with a way to inspect the set. A positive entry is justified by native states and an executed native map. It is not inferred from proximity, color, or resemblance.

### Theorem 2 — Unmixed, bijective continuation of a whole class

For a general partial function, \(C\) has an unmixed, bijective continuation as the whole new class \(D\) precisely when

\[
f|_C:C\longrightarrow D
\text{ is bijective},
\qquad
f^{-1}(D)=C.
\tag{4}
\]

The first condition excludes deletion, coalescence and partial coverage of \(D\). The second excludes additional incoming members. For a partial injective native survival map, this can be checked from the incidence data: row \(C\) and column \(D\) each have one nonzero entry, no member of \(C\) dies, and no member of \(D\) lacks a predecessor.

**Proof.** An intact continuation must preserve every selected member, introduce none, identify none, and cover the whole proposed new unit. Those statements are exactly (4). Conversely (4) provides the required one-to-one native continuation of the entire old membership. ∎

This licenses a whole-class persistence assertion without a merge, loss or coalescence qualification. It is stronger than merely filling a whole current class: the latter requires only \(f(E)=D\) for the selected set \(E\). For example, if \(f(a)=f(b)=x\), selected \(E=\{a\}\) fills \(D=\{x\}\), although another origin also arrives there. Its badge may remain on \(D\), with the coalescence explicitly recorded.

Neither assertion licenses freezing a coordinate that denotes a changing native value. A root can retain its selection badge while its complex coordinate changes. A behavioral class can retain its members while its answer glyphs change.

### 3.2 The resulting design decisions

For one fully specified native history:

| Derived fact | Display and reading |
|---|---|
| Condition (4) holds | Keep the selection badge on one whole class; update any changed answers. |
| A wholly selected old class has multiple nonempty destinations | Depict all its nonempty native subsets at their respective new classes: a genuine split of that selected cohort. For a partial selection use \(E\cap C\cap f^{-1}(D)\), not the whole row. |
| Several old classes have images in one new class | Depict the originating selections and their images. Their continuations meet in one observational class; under noninjective execution the images may coincide, so record coalescence rather than inventing distinct current subsets. |
| The image is a proper subset of a new class | Display that fraction or exact subset; do not select the rest of the class. |
| Some selected states have undefined images | Mark those states as deleted and retain their live successors separately. |
| Every selected image is undefined | Show disappearance, not a displaced or unmatched mark. |
| A return path induces a nonidentity permutation of classes | Show the exchange, even when the endpoint law is identical. |
| A verified presentation rename intertwines all operations and outputs | Explain the comparison by the rename; aligned native answers and class memberships are unchanged. |

For noninjective native executions, several native states may reach the same state. The record retains each original state's destination. Counts of origins and counts of distinct current states are different quantities and are labelled separately.

### 3.3 Why quotient arrows cannot be used as the updater

For partitions \(P_i\) of a fixed native set, define

\[
C\,R_{ij}\,D\iff C\cap D\ne\varnothing.
\]

Then

\[
R_{02}\subseteq R_{12}\circ R_{01},
\tag{5}
\]

because a native state in an old/new intersection belongs to some intermediate class, providing the two required incidences with the same witness. The inclusion can be strict. Take

\[
P_0=P_2=\{\{1\},\{2\}\},
\qquad P_1=\{\{1,2\}\}.
\]

The composed class relation permits \(\{1\}\to\{2\}\). Actual identity-preserving continuation does not.

The correct updater retains the exact selected subset \(E\) and applies

\[
E\longmapsto f(E),
\qquad
\text{then displays }f(E)\cap D
\text{ for each }D\in Q.
\tag{6}
\]

For retrospective questions about original selections, retain the origin-to-current map, with a distinguished deleted value. Never replace \(E\cap D\) by \(D\) unless the user explicitly selects the whole current class again.

This is the substantive difference between drawing a comparison and storing enough information to update it.

## 4. Ambiguity is a family of complete possibilities

Let \(\mathcal H(e)\) be the native histories compatible with the actual evidence \(e\). For each such history, compute its complete joint record \(J_h\): selected native destinations, selected subsets of current classes, and the requested event information. The warranted displayed answer is

\[
\mathcal J(e)=\{J_h:h\in\mathcal H(e)\}.
\tag{7}
\]

Duplicate answers may be collapsed in the current figure. The updater must still retain distinctions that a later permitted operation can expose.

There are three distinct readouts: exact current native destinations; the displayed class/count answer; and original-to-current provenance. Certainty about one need not imply certainty about the others. In the compiler output, complete functional lineages and latent choices are retained in the field named worlds. Current-answer records omit origin identities; origin-annotated summaries are not claimed to be complete histories.

In particular,

\[
\{\{D_1,D_2\}\}
\ne
\{\{D_1\},\{D_2\}\}.
\tag{8}
\]

The left side says that both selected subsets coexist in one known outcome. The right side says that one is the actual continuation and the evidence does not determine which.

The renderer uses conjunction within a panel and alternatives between panels. It also prints the selected membership or selected fraction of every relevant class. Thus a reader does not have to infer whether two branches mean “both” or “one of these.”

### Correlations must survive composition

Suppose a controller chooses a bit \(b\) once. It executes either identity or a swap according to \(b\), and later reuses that same bit. The two possible histories are

\[
(\mathrm{id},\mathrm{id})
\quad\text{or}\quad
(\sigma,\sigma).
\]

Both return the selection. Treating the choices at the two times as independent invents histories \((\mathrm{id},\sigma)\) and \((\sigma,\mathrm{id})\), which exchange it.

The executable records the hidden bit under a native event key. Reusing the key reuses the bit. A new key means an independent choice. Current agreement of the possible answers is reported separately from the number of retained native histories.

### Theorem 3 — Exact readings after arbitrary fresh sequences

Construct the first quotient figure without choosing a class. After any class is selected, initialize either its entire membership or a family of possible singleton memberships, according to the chosen use. Update every compatible native history by the actual native event and restrict by every actual observation. Decode using (6)–(7).

For every initial class and every finite admissible event-and-observation sequence, the result is exactly the set of task answers permitted by the native model.

**Proof.** Initially the stored possibilities are exactly the selected native states under the declared policy. At a native update, applying its actual map extends precisely the admissible histories. A hidden event branches according to its actual native alternatives and retained choice constraints. An observation removes precisely the histories whose native report disagrees. Explicit reselection or adoption initializes the declared new current selection and origin epoch, while retaining all compatible latent native choices; it changes the query without rewriting the native history. These cases establish the history invariant by induction. Intersecting each surviving selected subset with the computed current partition merely reorganizes the same native destinations. It neither invents a destination nor deletes a compatible one. ∎

The proof does not depend on which class the reader selects or on anticipating their sequence.

## 5. Derive memory and attainable observations

### 5.1 Current classes and update memory are different quotients

The current partition answers experiments under the current law. Required memory distinguishes histories according to what allowed *future changes* can expose.

If current units were instead defined by every possible future law change, two states that a later edit separates would already be separate. That would solve a different use and conceal the requested class-splitting event.

For a finite native protocol, enumerate configurations that record:

* the current native law and native state;
* the exact selected subset or origin-to-current map;
* actual latent choices whose reuse constrains future events;
* a finite monitor for any history events the use asks to report.

These fields come from the source and use. They are not inferred graphical identities. If the available laws, latent choices or required history are unbounded, the following finite memory bound is not asserted.

Let \(K\) be a set of native configurations consistent with the evidence. Its deterministic evidence update is

\[
F_{a,v}(K)
=
\{c':\exists c\in K,\ c\xrightarrow{a,v}c'\}.
\tag{9}
\]

The empty set records inconsistent evidence. Its output is the set of complete required answers for its members. Minimize the reachable deterministic machine (9) by output-and-successor refinement.

### Theorem 4 — Minimum exact online state

Two reachable evidence states can be identified precisely when every admissible future action/report sequence yields the same task-answer family and the same feasibility result. If the quotient has \(r\) states, a deterministic exact online updater needs and can use \(r\) distinct combined display-and-memory states; a binary encoding needs \(\lceil\log_2 r\rceil\) bits.

**Proof.** Equivalent evidence states have equal current outputs and equivalent successors, so their quotient implements the decoder by induction. If two distinguishable evidence states produced the same implementation state, a distinguishing future sequence would force the implementation to return the same answer where the native task requires different answers. ∎

This is the residual-state argument underlying deterministic automaton minimization [R4], applied after native histories and observation constraints have been compiled. It charges information in the visible display as well as information hidden in the software.

For \(N\) native configurations, there are at most \(2^N\) evidence states. The exponential bound is a real construction cost. Storing a selected set requires at most \(n\) membership bits; storing a partial functional lineage of \(k\) origins requires \(k\lceil\log_2(n+1)\rceil\) bits, before law tables, names and latent choices. These are sufficient bounds, not universal minimum-memory claims.

### 5.2 When a further observation can resolve the answer

Use only observation actions that exist in the native protocol, including their state changes, reports, availability and prices.

Restrict to reachable, nonempty evidence sets. An available decision must be legal for every still-possible native configuration and guarantee a feasible report or successor; silence, failure or nontermination must have its actual protocol semantics. For unit-cost decisions let \(W_0\) be the evidence states whose required answer is unique. Iterate

\[
W_{j+1}
=W_j\cup
\left\{
K:\exists a\text{ available at }K,\
\forall v\text{ feasible},\
F_{a,v}(K)\in W_j
\right\}.
\tag{10}
\]

In a finite protocol this terminates. The first rank of \(K\) is its minimum guaranteed worst-case number of decisions. A witnessing decision decreases the rank on every possible report. A state outside the fixed point admits no guaranteed finitely terminating resolving policy.

**Proof.** Induct on the depth of a finite decision tree. A depth-\(j+1\) tree first takes an available decision and has depth at most \(j\) after every feasible report, exactly as in (10). Conversely a guaranteed terminating finite-branching decision tree has finite depth: an unbounded-depth tree would have an infinite branch. Thus every guaranteed policy is covered. ∎

For different prices and a specified decision horizon \(H\), compute the corresponding finite dynamic program, charging each native decision and taking the maximum over its possible reports. Equation (10) itself asserts optimality for the declared unit-cost decisions, not unqualified optimality under arbitrary physical costs.

The supplied observation planner constructs (10) directly from a finite machine. It permits only a native operation and a read of the current output. It distinguishes identifying the original selected member from identifying its current native state. It does not introduce an identity sensor.

The executable permits a configurable search budget up to 100,000 evidence states. Exhausting that budget returns an explicit incomplete status and exit code 2. Its certified unresolvable result is returned only after complete exploration and a losing-set check. The mathematical finite procedure terminates without this engineering cap; a capped search that stops early establishes no impossibility.

## 6. The graphical vocabulary is an output

The following choices are made after the native computations.

1. **A selectable cell denotes one derived behavioral class.** Its native membership can be inspected.
2. **An experiment column denotes one actual native word.** The entry denotes the exact output of that experiment. Equal entries mean equal answers, not native identity.
3. **A comparison-matrix entry denotes (3).** Its count is a native count; its inspection text gives the actual source states.
4. **A selection fill denotes the exact subset selected in that class.** A partial fill is labelled with the actual fraction and membership.
5. **Different possible-history panels are alternatives.** Multiple selected cells within one panel coexist.
6. **A deletion record denotes an undefined native successor.** It is not merged with a missing observation.
7. **An explicit rename certificate relates presentations.** Row order and screen position do not establish that relation.

This vocabulary is proposed because equality, partition membership, incidence, cardinality and alternative histories are the relations established by the native calculation. It is not an input dictionary pairing preselected features with marks.

The particular typography, colors and ordering are design choices. The mathematics does not identify a uniquely optimal aesthetic layout. Exact labels and the reading rules make those choices irrelevant to the truth of the comparison. Larger results can be paginated or scrolled without shrinking distinct semantic cells into indistinguishability; their additional inspection work must be charged.

This is a formal reading guarantee. The software checks do not establish human reading speed, comfort or superiority over a well-authored native diagram.

### Presentation invariance

For a permitted rename \(\rho:S\to S'\),

\[
\delta'_a=\rho\delta_a\rho^{-1},
\qquad
o'=o\rho^{-1}.
\]

Induction on words gives

\[
o'(\delta'_w(\rho(s)))=o(\delta_w(s)).
\tag{11}
\]

Therefore \(\rho([s]_P)=[\rho(s)]_{P'}\). All support sets, selected subsets and possible-history panels transform by the same bijection. The reader's answer is invariant, even if sorting by the new identifier moves every row.

If no native identity or rename witness is available, enumerate all admissible identifications and retain their complete alternative records. A symmetry that exchanges two candidates forbids selecting one invariantly from the unpointed evidence: an invariant selected candidate would have to equal its exchanged image. A reader's later explicit selection can break that symmetry. A silent internal name cannot.

## 7. Complete discrete demonstration

### 7.1 Source given before the depiction

There are four native states, one operation called tick, and a binary lamp:

| State | Lamp | Tick in \(M_0\) |
|---|---:|---|
| 1 | 0 | 3 |
| 2 | 0 | 4 |
| 3 | 1 | 1 |
| 4 | 1 | 2 |

The initial use asks for every future lamp reading under repeated ticks. The permitted changes include executing ticks and editing an entry of the tick table while retaining native state identities.

No classes, signatures, class correspondences, layout, or animations are supplied.

The compiler starts with \(\{1,2\}\mid\{3,4\}\). Tick respects these two groups, so refinement stops. It has discovered

\[
A=\{1,2\},\qquad B=\{3,4\},
\qquad A\xrightarrow{\mathrm{tick}}B,\quad B\xrightarrow{\mathrm{tick}}A.
\]

Here \(A,B\) are explanatory names introduced after the computation. The executable's local class identifiers are not persistent names.

### 7.2 One native edit changes the warranted units

Change only

\[
\delta(2):4\longmapsto2.
\]

Call the new machine \(M_1\). Its outputs have not changed.

The first refinement separates 1 and 2, since their next lamps are 1 and 0. The second separates 3 and 4, since after two ticks their lamps are 1 and 0. The complete result is:

| Native state | Lamp now | After one tick | After two ticks | Derived class |
|---|---:|---:|---:|---|
| 1 | 0 | 1 | 0 | \(\{1\}\) |
| 2 | 0 | 0 | 0 | \(\{2\}\) |
| 3 | 1 | 0 | 1 | \(\{3\}\) |
| 4 | 1 | 0 | 0 | \(\{4\}\) |

For following the members of the initially selected \(A\), the derived comparison is:

| Old class | New \(\{1\}\) | New \(\{2\}\) | New \(\{3\}\) | New \(\{4\}\) |
|---|---:|---:|---:|---:|
| \(A=\{1,2\}\) | 1 | 1 | 0 | 0 |
| \(B=\{3,4\}\) | 0 | 0 | 1 | 1 |

Both descendants of each selected cohort exist. This is a real split of a behavioral class caused by a changed law.

For one unknown member of \(A\), the correct answer instead has two alternative panels: selected \(\{1\}\), or selected \(\{2\}\).

For the response-behavior policy, the old alternating behavior of \(A\) persists only at state 1. Thus that policy gives \(A\mapsto\{1\}\), and the old behavior of \(B\) gives \(B\mapsto\{3\}\).

The behavior correspondence is itself derived: minimize the disjoint union of \(M_0\) and \(M_1\), and relate classes that have equal answers to every native word. It is a partial bijection between response functions. It is not the cohort-incidence relation.

### 7.3 A fresh sequence after selection

After the first figure has been made, select either displayed class. For example, select cohort \(A\), edit to \(M_1\), tick, restore \(M_0\), edit to \(M_1\) again, then delete native state 3 while redirecting any surviving transition to 3 toward state 1.

| Step | Exact selected live states | What the figure must disclose |
|---|---|---|
| Initially | \(\{1,2\}\) | One whole current class. |
| Edit to \(M_1\) | \(\{1,2\}\) | Two simultaneous singleton classes. |
| Execute tick | \(\{3,2\}\) | Their actual native successors. |
| Restore \(M_0\) | \(\{2,3\}\) | One selected member of each two-member class; neither class is wholly selected. |
| Edit to \(M_1\) again | \(\{2,3\}\) | Exactly the two singletons selected before re-coarsening. |
| Delete 3 | \(\{2\}\) | The trajectory originating at state 1 disappears at current state 3. State 2 remains, selecting only half of the new class \(\{1,2\}\). |

Deletion also changes the law of surviving transitions according to its explicit redirect rule. The new current classes are recomputed. A zero successor and an unobserved successor have different encodings.

For the minimal merge counterexample, start in \(M_1\), select \(\{1\}\), restore \(M_0\), then edit back to \(M_1\). The answer is \(\{1\}\). Following class arrows alone permits the false additional answer \(\{2\}\). Selecting the whole merged class again would intentionally change the answer to \(\{1\}\) and \(\{2\}\).

### 7.4 Same endpoints, different paths

In \(M_0\), compare no tick with one tick. Both end at exactly the same native machine description. Following the selected cohort \(A\), no tick leaves \(A\), while one tick takes it to \(B\). One tick exchanges the two classes; two ticks return them.

The endpoint picture alone cannot identify which happened. A supplied operation log can. A hidden shared-bit controller acting twice gives return in both possible histories, as in §4.

A genuine presentation rename is a different event. For example, exchanging identifier 1 with 4 and 2 with 3 while conjugating the law and lamp table preserves every native experiment after applying that same bijection. Its comparison is warranted by (11), not by nearest-row matching.

### 7.5 Change the use

If the requested capability is only the current lamp, both \(M_0\) and \(M_1\) have the same two classes \(A,B\). The edit does not warrant splitting their current-output marks.

If the capability includes future tick experiments, it does warrant four classes in \(M_1\). If the capability is to preserve the old response function, only state 1 continues old \(A\)'s behavior. These are three different warranted designs for the same native edit.

### 7.6 An attainable extra observation

Suppose the selected state is one unknown member of \(\{1,2\}\).

Under \(M_0\), every sequence of ticks and lamp reads gives the same outputs for the two possibilities. No such observation strategy identifies the member. The permutation \((1\ 2)(3\ 4)\) preserves the complete native test system and exchanges the initial possibilities.

Under \(M_1\), an immediate lamp read gives 0 in both cases. Execute one tick and then read the lamp. A report of 1 identifies initial state 1 and current state 3; a report of 0 identifies initial state 2 and current state 2.

With one unit charged for a tick decision and one for a lamp read, two decisions are necessary and sufficient. No single available decision resolves the ambiguity: a tick gives no report, and the immediate read agrees. The finite observation planner derives and verifies this policy.

For uncertainty between no tick and one tick from initially known state 1 in \(M_0\), a current lamp read alone distinguishes current states 1 and 3. The required observation changes with the actual native alternatives.

## 8. Transfer to independently specified material

A separate reviewer specified a six-state system with two operation symbols. The compiler was given only the native tables and the use. The reviewer computed the expected answer separately by reachability in the pair-state graph.

| State | Lamp | \(a\) | \(b\) before edit |
|---|---:|---|---|
| \(p\) | 0 | \(r\) | \(p\) |
| \(q\) | 0 | \(s\) | \(q\) |
| \(r\) | 0 | \(u\) | \(p\) |
| \(s\) | 0 | \(v\) | \(q\) |
| \(u\) | 1 | \(u\) | \(u\) |
| \(v\) | 1 | \(v\) | \(v\) |

For all words over \(\{a,b\}\), the original classes are

\[
\{p,q\},\quad\{r,s\},\quad\{u,v\}.
\]

Edit only \(b(s):q\mapsto u\). The newly inferred classes are

\[
\{p\},\quad\{q\},\quad\{r\},\quad\{s\},\quad\{u,v\}.
\]

The native experiment \(b\) separates \(r,s\); \(ab\) separates \(p,q\). The compiler must propagate the second distinction backward through an operation. Comparing current outputs or one-operation signatures would miss it.

The cohort-incidence matrix is

\[
\begin{pmatrix}
1&1&0&0&0\\
0&0&1&1&0\\
0&0&0&0&2
\end{pmatrix}.
\]

Thus two classes split and one remains intact. For preserving old response behaviors, old \(\{p,q\}\) matches only new \(\{p\}\), old \(\{r,s\}\) only new \(\{r\}\), and \(\{u,v\}\) persists.

Now change the allowed test language to words over \(\{a\}\) only. The same edit leaves all three original classes intact because no permitted experiment uses the changed \(b\) law.

This is an independent finite-input transfer check, not a human usability experiment or a claim of a blinded trial. The input and expected results are separated in the supplied files.

## 9. The square-root discriminator, derived from the equation

Write a coefficient path as

\[
t(s)=e^{i\theta(s)}
\]

using the continuous real argument determined by its initial value. If the selected root starts at \(z(0)\), its only continuous continuation is

\[
z(s)=z(0)
\exp\!\left(\frac{i}{2}(\theta(s)-\theta(0))\right).
\tag{12}
\]

It solves \(z(s)^2=t(s)\). Uniqueness follows directly: the ratio of any two continuous lifts with the same start takes values in \(\{1,-1\}\), hence is constant on the interval and equals 1. This is the explicit instance of covering-space path lifting [R5].

For a closed coefficient path of winding \(w\),

\[
z(1)=(-1)^wz(0).
\tag{13}
\]

Therefore:

* Reading the unordered pair requires the current coefficient, and a return to the coefficient returns to the same pair.
* Following one initially selected root requires the actual lifted path information. One positive circuit sends \(+1\) to \(-1\).
* Following the root through two positive circuits returns it to \(+1\).
* With only equal endpoint coefficients and unrestricted paths, both parities remain possible.

The display can consist of two static root-pair panels and a selected-root comparison. It need not animate the roots. When parity is known, connect the actual lifted selection. When it is unknown, show two alternative complete matchings of the two roots. Do not show both endpoints as simultaneous descendants of one selected root.

At the fixed base coefficient, winding parity is sufficient memory for the selected-root task and one bit is necessary when both parities are attainable. For intermediate coefficients, the current coefficient and a branch relative to a declared local argument are also required. Changing that argument chart changes the branch code, not the selected native root.

### Acquiring the path evidence

Finite coefficient samples without a bound on intervening motion do not determine parity. One may insert a full turn between sample times without changing any sample.

If a genuine native bound guarantees total variation of the continuous real argument less than \(\pi\) in each gap, the signed shortest angular increment between successive exact samples is the actual net increment. Accumulate those increments and use (12) at the sample times. This does not reconstruct the unobserved intermediate trajectory. The strict bound supplies uniqueness; at a gap bound of \(\pi\), positive and negative half-turns have identical endpoint reports and opposite lifted endpoints.

A specified angular-speed bound \(\Omega\) is sufficient when the sampling gaps satisfy \(\Omega\Delta s<\pi\). Charge the acquisition of those samples and the provenance of the bound. An instrumented winding-parity log is another possible native observation if it actually exists. Repeated coefficient-only observations after the loop cannot reconstruct erased parity.

The earlier Q146 construction treats sharper observation contracts, including noise [R2]. This report uses only the exact-sample bound just proved.

### A native stability bound

Let \(d\in[0,\pi]\) be the shorter angular distance between two coefficients. The bottleneck angular distance between their unordered root pairs is exactly \(d/2\): matching the closer halves attains it, while the other matching has angular separation \(\pi-d/2\).

Their bottleneck Euclidean distance is consequently

\[
2\sin(d/4).
\]

Since the coefficient chord distance is \(2\sin(d/2)\),

\[
d_{\mathrm{root\ pairs}}
\le
\frac1{\sqrt2}|t-t'|.
\tag{14}
\]

The ratio for \(d>0\) is \(1/(2\cos(d/4))\), and equality in the bound occurs at \(d=\pi\). This concerns unordered pairs. No corresponding endpoint-only bound can distinguish a selected root after a loop: the endpoint coefficient distance is zero while the two selected-root outcomes can be distance 2 apart.

## 10. What stability should measure

For a fixed native set and identity-preserving law changes, consider the task “does replacing state \(s\) by state \(t\) preserve every requested test answer?” Define

\[
d_{\mathrm{eq}}(P,Q)
=
\frac{
|\{\{s,t\}:s\ne t,\ [s\equiv_P t]\ne[s\equiv_Q t]\}|
}{\binom n2}.
\tag{15}
\]

For \(n<2\), define this distance as zero.

This is the disagreement rate of that native substitution question under a uniform choice of an unordered pair. It is justified independently of a layout. Draw one binary cell for every pair. The fraction of changed cells is exactly (15). Under a rename, align the native pairs by its actual bijection and the distance is zero.

In the four-state example, exactly the pairs \(\{1,2\}\) and \(\{3,4\}\) change their answer, so \(d_{\mathrm{eq}}=2/6=1/3\). The comparison matrix makes these changes explicit.

A small native edit need not warrant a small behavioral change. For every \(n\ge2\), take zero-output states \(q_0,\ldots,q_{n-1}\), a one-output state \(r\), an operation \(a\) cycling the \(q_i\) and fixing \(r\), and an operation \(b\) initially fixing every state. Initially all \(q_i\) are equivalent. Change the single entry \(b(q_0)\) to \(r\). Every pair \(q_i,q_j\) is now distinguished by a word \(a^kb\) that moves \(q_i\) to \(q_0\) but not \(q_j\).

The normalized table-edit distance is \(1/[2(n+1)]\), while the equivalence distance is \((n-1)/(n+1)\). Their ratio is \(2(n-1)\). Therefore no size-independent Lipschitz constant can bound this behavior distance by normalized table-edit distance. Hiding the growing split in order to make the animation smoother would conceal a real change in the stated use.

A second exact option is available when the use specifies finite probes and weights: allocate one labelled stripe per probe with its given weight. The total width of stripes whose answers differ equals the weighted native answer-disagreement rate. The weights must come from the query model, not be chosen afterward to manufacture a stability claim.

## 11. Baselines, including when they are correct

| Baseline and advertised reading | Conclusion in the examples | Assessment |
|---|---|---|
| Recompute each current quotient; regard an unchanged local class name or row number as persistence | Can exchange native meanings after a law edit or rename | Incorrect for following selected members unless the native comparison is also provided. |
| Match finished glyphs by equal response signature | Old \(A\) matches state 1 in \(M_1\) | Correct for preserving the old response function; omits state 2 for the cohort use. |
| Keep one old class mark intact through every edit | Conceals that 1 and 2 give different future lamp readings in \(M_1\) | Incorrect if the mark still promises one response behavior. Subdividing it with the derived witness repairs it. |
| Freeze every native-state position and retain every native identity | Can correctly follow identified states | A valid baseline. It still needs the derived grouping and change evidence to explain class split, merge, and uncertainty. It uses native-state detail even where the current use permits compression. |
| Compose class-incidence arrows through a merge | Adds state 2 to the continuation of selected state 1 | Incorrect, by (5); exact subset or lineage memory repairs it. |
| Match roots by principal sign or old coordinate at the endpoint | Returns the selection to \(+1\) after one coefficient circuit | Correct for a fresh principal-root query; incorrect for the continuously followed selection. |
| Full native tables and a correct symbolic interpreter | Computes all the same answers | Correct. The proposed figure makes the derived classes and simultaneous-versus-alternative comparisons directly selectable; no unconditional speed advantage is claimed. |

A canonical redraw or frozen layout is not inherently false. The error occurs when a convention about its names or positions is offered as evidence of native continuation. Adding the exact comparison can make either baseline a valid implementation of the construction.

## 12. Construction, memory and reader costs

Let \(n\) be the number of native states, \(a=|A|\) the number of native operation symbols, \(b=|B|\) the number permitted in tests, \(k\) the number of inferred classes, \(p\) the number of retained distinguishing words, and \(\ell\) their maximum length. The soft-\(O\) notation below suppresses sorting factors; native symbol and identifier lengths are separately charged.

| Work | Explicit charge |
|---|---|
| Expand a compact finite native source | Its actual state/table enumeration cost; not assumed polynomial in the compact input length. |
| Read one explicit native law | \(an\) transition entries and \(n\) output entries, plus identifier/value lengths. |
| Compute the quotient by sorted refinement | \(O((b+1)n^2\log(n+1))\) with a straightforward implementation, plus output comparisons and ordering the action symbols. |
| Produce witnesses with the supplied all-pairs breadth-first searches | Conservative unit-symbol bound \(\widetilde O(bn^4+n^5+an)\); auxiliary working storage up to \(O(an+n^3)\), plus returned certificates. |
| Evaluate \(p\) labelled probes of length at most \(\ell\) | \(O(np\ell)\) native transition evaluations. |
| Compute one known-event incidence matrix | \(O(n)\) native map evaluations after the partitions are known; at most \(n\) nonzero entries for a partial function. |
| Retain one selected cohort | At most \(n\) membership bits, or a lineage map when original-state queries are required. |
| Retain \(h\) possible histories explicitly | Multiply the lineage and latent-state costs by \(h\). With \(c\) independent reusable hidden keys there may be \(2^c\) histories, each storing \(c\) choice bits and its lineage. Shared data may reduce storage without deleting correlations. |
| Derive the minimum finite residual updater | Up to \(2^N\) reachable evidence states for \(N\) native configurations, followed by finite partition refinement. |
| Show two quotient descriptions | Their labelled tests or operation arrows, native dictionary when needed, and the comparison entries actually used. |
| Read one known cohort comparison | Inspect its nonzero destination entries, their selected subsets/counts, and any deletion record. |
| Read \(h\) genuinely different alternatives | Inspect the relevant entries in every alternative, unless an explicitly proved compression is used. |
| Resolve a sensor ambiguity | The actual decisions and observation reports chosen by (10), including any native operation needed before a read. |

The all-pairs witness routine favors a small complete implementation over the best asymptotic algorithm. Its cost is not hidden behind the faster partition-refinement bound.

The HTML reader retains its event transcript for inspection. That storage grows with the transcript length; it is not the minimized updater of Theorem 4. The compiler retains exact lineages and latent choice values. The observation planner implements the finite decision synthesis of (10). The report proves residual minimization but does not claim that the executable minimizes arbitrary dynamic-law protocols.

## 13. Reproduction and verification

The native compiler, observation planner and mathematical verification programs use the Python standard library. The optional browser verification additionally needs Playwright and a Chromium installation. PNG regeneration needs Matplotlib; the SVG builder otherwise uses the standard library. From the extracted directory:

~~~bash
python3 q198_engine.py example.json > example-result.json
python3 q198_engine.py transfer.json > transfer-result.json
python3 verify_engine.py
python3 check_transfer.py
python3 q198_observe.py --self-test
python3 verify_roots.py
python3 verify_reader.py
~~~

The compiler accepts native machine tables, the allowed test actions, an initial selection, and native event records. Its output includes inferred classes, actual distinguishing experiments, exact native incidences, current possible selections, and separately retained histories. Local class identifiers are rebuilt from each law and have no identity significance across snapshots.

The interactive reader supports native-table loading, selection after construction, fresh operation sequences, transition edits, renames, deletions with an explicit redirect, the three selection policies, correlated hidden choices, and feasible lamp reports. It preserves learned native choice constraints when the user makes a new selection. The browser interface accepts up to 32 states and uses strings, booleans, null or safe integer JSON tokens as exact output symbols; other exact output symbols can be written as strings. These interface restrictions are narrower than the finite mathematical theorem. Its graphical readout is checked against the Python compiler, and its scripted controls are exercised in a browser. The precise executed results are recorded in the accompanying verification record.

The mathematical checks compare the compiler with independently written native calculations. They include exhaustive small-machine equivalence checks, a separate pair-reachability oracle, rename equivariance, the two-operation transfer, merge followed by split, genuine split versus unknown-member alternatives, correlated hidden choices, coalescing histories, and the one-entry instability family. These finite checks support the implementation. Theorems 1–4 establish the unbounded finite-sequence claims.

## 14. Scope, relation to the cited work, and disposition

Q149 establishes compatible graphical choices after a compatibility demand and legal witness type are specified [R1]. Q146 optimizes tracking after its observation contract and selected native solutions are specified [R2]. Q187-02 derives current behavioral units and coordinate proposals from native experiments [R3].

The additional step here is to infer what a current unit is allowed to mean *across changes*: derive distinct cohort and response-function continuations; detect when a whole class must become several graphical units; retain exact selections through later coarsening; preserve whole-history alternatives and their correlations; and use the stated native observations to decide whether ambiguity can be resolved. Equations (3)–(10) connect these decisions to the selectable figure.

There is no universal terminating algorithm for equivalence of arbitrary program-specified infinite systems. To see the obstruction, compare an always-zero process with a process that simulates an arbitrary program and changes its output to one exactly when that program halts. Equality of their complete future response functions decides nonhalting. The finite theorem therefore states its recognizable scope; the continuous root case is resolved directly by (12). This boundary is not substituted for the constructive answer.

| Request obligation | Resolution |
|---|---|
| Start with native mathematics and a use | Native finite operation/output laws and specified test languages; equation and path model for roots. |
| Discover the units and distinctions | Counterexample refinement, Theorem 1, with actual separating experiments. |
| Infer persistence without supplied feature correspondences | Native incidence construction (3), intactness criterion (4), and derived equality-of-behavior matching. |
| Reader selects after the first figure and gives a fresh sequence | Uniform update theorem and interactive reader. |
| Recognize split, exchange, disappearance and presentation change | Native subset comparison, path executions, deletion records and rename proof (11). |
| Distinguish ambiguity from multiple actual descendants | Whole-history alternatives (7)–(8), with retained correlations. |
| Compare equal endpoints reached by different paths | Discrete tick loop, reused hidden choice, and root winding parity. |
| Choose another observation only when attainable | Finite resolving-policy criterion (10) and native tick/read examples. |
| Show how use or variation changes the design | Current lamp versus future response; cohort versus behavior; removal of \(b\) from the transfer test alphabet. |
| Explain baseline conclusions | Section 11 specifies the decoder and resulting correct or incorrect conclusion for each baseline. |
| Charge resources and justify stability | Section 12, exact query-disagreement geometry, one-edit lower-bound family and root-pair bound. |

The requested construction is complete for the stated finite native scope, with a separate exact analytic verification of the supplied discriminator. No feature-matching oracle, silent global naming choice, or unperformed human experiment is used to support that conclusion.

## References

**[R1]** Project Q149, *Choosing marks that agree over an entire subject*, at the commit linked in the request. <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e3379a5/archive/docs/research/addressed/Q149.md>.

**[R2]** Project Q146, *What must be observed to follow one selected solution?*, at the commit linked in the request. <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e3379a5/archive/docs/research/addressed/Q146.md>.

**[R3]** Project Q187-02, *From native mathematics to a proposed concept and a usable figure*, especially its frozen discovery guide and worked derivations, read from the exact supplied archive. <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/research/responses/pending/Q187-02-complete.zip>. Archive SHA-256: a44506f6397e51364115ad606bf5f5679d42a5f9562a1b6c2eebd32181b7f68f.

**[R4]** Cornell CS 4120, *Automating Lexical Analysis*, section “DFA minimization”: native-state equivalence, separating words and refinement. <https://www.cs.cornell.edu/courses/cs4120/2022sp/notes/leximpl/>.

**[R5]** Allen Hatcher, *Algebraic Topology*, §1.3, Proposition 1.30 and the following path-lifting statement, printed pp. 60–61. <https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf>.
