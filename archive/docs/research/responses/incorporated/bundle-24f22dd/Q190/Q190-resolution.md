# Q190 · Inventing a drawing and its reading convention together

## Result

There is a constructive answer for effectively finite briefs with explicit physical and reader resources. Search over the marks, their placement, the assignment of native names to selectable sites, and the reading procedure together. Derive additional readings by running the same physical operations beyond the prescribed procedure. Judge their outputs against the native mathematics. Assign a disadvantage only when a specified reader policy, required guarantee, or resource limit connects an additional reading to a consequence.

This report supplies two levels of construction:

1. **An exact, directly applicable construction for finite equivalence-class selection.** It starts with a native partition and a blank calibrated strip. It derives whether equivalence should be read through pigment equality, spatial continuity, or both, and derives the arrangement. Its optimum, tradeoffs, and infeasibility conditions have closed-form proofs. The executable also exhausts small physical arenas independently.
2. **A terminating joint-synthesis procedure for bounded finite physical and native models.** It does not require a supplied renderer, registration, feature catalogue, or menu of completed diagram types. Its completeness is relative to explicit finite bounds and reader operations; it makes no efficiency claim for arbitrary briefs.

The construction includes endpoint trajectories, actual swap histories, and wire-free subdivisions as controls. It distinguishes a true equality in one displayed state from equality forced by the source laws. All probabilities below describe stipulated controllers. No reader experiment was performed.

## 1. What is supplied, and what is invented

### 1.1 Native input

The brief supplies:

- An effectively enumerated finite family \(\Omega\) of legal native states, and a state \(x_0\) to depict when a particular specimen is requested.
- Finite queries \(Q\), their answer types, and a decidable native verifier \(V(x,q,z)\).
- Any required evidence or physical act. For example, “return a terminal name,” “select exactly this native equivalence class,” and “return two incidences witnessing a two-step path” are different requirements.
- The consequences relevant to the use: an incorrect answer, an inadmissible edit, an extra required inspection, a memory limit, or a valued additional answer. These are native or task conditions, not names of visual defects.

An infinite mathematical family is admitted here only if a supplied proof reduces all promised correctness and warrant claims to a finite complete abstraction. A native decision procedure alone would not make all encoder maps from an infinite family finitely enumerable. A finite number of possible pictures also does not decide arbitrary mathematical entailment.

For a single finished drawing, the emitted result can be just \(E(x_0)\). The alternatives in \(\Omega\) establish what that drawing's evidence licenses. They need not all be delivered as illustrations. A universal proof and a view of one specified state have different native verification conditions.

### 1.2 Independent physical and reader input

Specify a finite physical arena, such as a calibrated array of addressable sites with a finite pigment alphabet. Also specify the available operations, their observations, their costs, and finite bounds on memory, inscriptions, teaching, and reading.

Examples of independent operations are:

- selecting all sites of the seed's pigment;
- extending a selection through adjacent foreground sites;
- continuing an interface with a specified ordered pair of pigments and tangent;
- comparing two addressed lengths;
- inspecting a literal name, selecting a local patch, or lifting and restarting a trace.

These operations are independent of the subject when their transition rules depend only on physical state and action parameters. Renaming native indices, changing their equivalence relation, or changing the native laws does not change those rules. A rule that charges a penalty whenever a crossing “is unnecessary for this source” is not an independent physical rule.

The reader must also have a declared way to learn the generated convention. A fixed alphabet for literal names and instructions is permissible: it is a communication resource, not a preassigned meaning for pigment, length, adjacency, or alignment. Name placement and the graphical meanings are synthesized. A hidden assignment known only to the designer is not a reading convention.

An operation's existence does not give a probability that a person will choose it. An optional error or transfer model must be stated separately. It may be a conditional model, an adversarial guarantee required by the use, or a model supported by observations. If none is supplied, the procedure reports availability and native validity without converting them into distraction scores.

### 1.3 Synthesized output

A candidate design has the form

\[
D=(E,\alpha,L,P).
\]

Here \(E\) maps legal native states to physical inscriptions; \(\alpha\) associates readable native names with physical addresses or selected sets; \(L\) is the teachable convention; and \(P\) is a reader program using the available operations. The association \(\alpha\) must itself be recoverable through the counted annotations or teaching.

The synthesis chooses all four. It does not receive a source-to-pigment assignment, a source-to-position assignment, a drawing to repair, or a declaration that a particular visual relationship is distracting.

The encoder and convention must work uniformly on the declared native family. If source-specific instructions or a memorized answer table are allowed, their information and preparation costs are charged. For a one-off physical-action task, printing the answer does not substitute for performing the required selection or tracing act.

## 2. A finished construction from a blank strip

This is the executable handoff. Its narrower scope is explicit: **finite native equivalence classes, separately addressable named indices, and exact class selection on a one-dimensional calibrated field**.

### 2.1 The initial brief

The source gives four distinct native names and a partition:

\[
N=\{a,b,c,d\},\qquad
\Pi=\{\{a,c\},\{b,d\}\}.
\]

The use is: given a seed name, physically select exactly its equivalence class. Selection starts empty. Each name requires a distinct addressable occupied cell. This distinct-address requirement is part of this example's output contract; it is not a restriction on every possible diagram.

The device supplies a blank strip of \(W\) cells, two distinguishable pigments, and two unit-cost commands. The initial training/program budget permits **one designated command for all seed names**, after locating the seed. It does not permit a query-indexed dispatch table. Which command to teach is an output of synthesis. The commands are:

\[
\begin{aligned}
P(s)&=\{t:\text{occupied cell }t\text{ has the pigment of }s\},\\
F(s)&=\{t:\text{a path of adjacent occupied cells joins }s\text{ to }t\}.
\end{aligned}
\]

The first command compares pigment; the second expands through foreground regardless of pigment. Both can be implemented as ordinary selection commands. Their unit costs are device-command costs, not assertions about human visual processing speed.

Literal name labels occupy a separate annotation plane. They do not create paths in the field on which \(F\) operates. The seed name has already been located when the measured selection begins. Labels and this preparation are equal resources in the controlled comparison; human label-search time is not measured.

Nothing says which pigment means which class, where any name belongs, which command is the convention, or that a blank gap should be introduced.

### 2.2 Search and interpretation

Enumerate every injection of the four names into the \(W\) cells, every pigment assignment to the occupied cells, and each available command as a possible primary convention. For each seed, run the physical command and translate its selected cells through the candidate name assignment. Retain a primary convention exactly when its returned native set is the required class for every seed.

Then run the other command too. This derives additional selected sets directly. There is no input list of harmful alignments or grouping features.

At \(W=7\), the search has exactly

\[
\binom74\,4!\,2^4=13{,}440
\]

raw drawings. The exhaustive results are:

| Result | Number |
|---|---:|
| Drawings with a correct one-command primary | 2,352 |
| Drawings correct under pigment selection | 1,680 |
| Drawings correct under foreground selection | 768 |
| Drawings correct under both | 96 |
| Drawing/primary-command pairs | 2,448 |

The last number counts two possible primary conventions for each of the 96 drawings correct under both. These are exact finite counts, checked by `token_synthesis.py`.

### 2.3 The two resulting drawings

Use the same five-cell allocation for both:

| Drawing | Cell 0 | Cell 1 | Cell 2 | Cell 3 | Cell 4 |
|---|---|---|---|---|---|
| Compact task-only choice | \(a\), pigment 0 | \(b\), pigment 1 | \(c\), pigment 0 | \(d\), pigment 1 | blank |
| Both commands correct | \(a\), pigment 0 | \(c\), pigment 0 | blank | \(b\), pigment 1 | \(d\), pigment 1 |

The displayed convention for both can be identical: **tap the queried name, then select its pigment**. The first command returns \(\{a,c\}\) from either \(a\) or \(c\), and \(\{b,d\}\) from either \(b\) or \(d\).

The additional foreground selection differs:

- In the compact drawing, every seed returns \(N\), which is not its native class.
- In the separated drawing, every seed returns exactly its native class.

The latter arrangement and its gap were consequences of requiring the effects of both available commands to agree with the native relation. They were not supplied drawing instructions.

Both drawings have four occupied cells, four labels, the same allocated width, the same primary convention, and

\[
C^*=1.
\]

This is a minimum, not just the cost of a chosen reader: an empty selection cannot already be a nonempty native class, so at least one command is necessary. Both constructions attain that bound.

The occupied span increases from four cells to five. If span is charged, it is a cost. If the allocated five-cell field is the relevant resource, allocation is matched. The report does not silently identify these measures.

### 2.4 A consequence rather than a cue count

Use this explicit conditional controller: the query name is uniform on \(N\); the prescribed command is used with probability \(1-p\); the alternative command is used with probability \(p\). The controller has no access to the native truth table. A loss is one exactly when the selected native set is wrong.

Then

\[
R_{\rm compact}=p,\qquad R_{\rm separated}=0.
\]

The strict comparison holds for every \(p>0\). The code evaluates the illustrative value \(p=1/2\); it does not estimate \(p\) from people. In this two-class example the same bounds also hold for worst-case choice of the seed, so the improvement does not depend on uniform queries.

The extra selection is harmful under this controller because it produces a wrong native answer. If only pigment selection is available, this particular disadvantage disappears. If the source has one class \(\{a,b,c,d\}\), selecting all four is correct and the derived optimum is a contiguous, monochromatic four-cell field. Connectivity is then useful evidence.

It can also be useful without changing the partition. Suppose a subsequent task asks for all four names and the reader can accumulate successive selections by union. The compact drawing selects all four in one foreground command. In the separated drawing each single command selects just one proper class, so two commands are necessary and sufficient. This gives a conflict between primary-task robustness and the cost of the subsequent act. The whole-field selection is not intrinsically distracting; its native consequence depends on the requested use.

Across variable canvas widths and \(p>0\), the exact Pareto alternatives for the original source are

\[
(W,R)=(4,p),\qquad (5,0).
\]

Neither dominates the other. At \(p=0\), the narrower design dominates. At fixed allocated width five, the second design improves the stipulated error coordinate while preserving the primary optimum. No universal exchange rate between space and reliability is assumed.

## 3. A general solution for this scope

The small exhaustive experiment has a constructive theorem for arbitrary finite partitions under the same one-command convention budget. It optimizes among conventions with one globally designated primary. Arbitrary branching readers belong to the larger finite synthesis procedure in Section 6, not to these particular bounds.

Let \(n\) names be partitioned into \(k\) nonempty classes, with sizes

\[
n_1\le\cdots\le n_k,\qquad \sum_i n_i=n.
\]

Let there be \(r\ge1\) pigments and \(W\) cells. Define \(g=W-n\), the number of blank cells available when all names have distinct occupied cells.

### 3.1 Exact feasibility

**Pigment selection is a correct primary if and only if** \(W\ge n\) and \(r\ge k\). Every native class must be monochromatic, and different classes need different pigments. Otherwise a pigment selection either omits a class member or includes a member of another class. Those conditions are also sufficient.

**Foreground selection is a correct primary if and only if**

\[
W\ge n+k-1.
\]

Each class must occupy one consecutive foreground run; distinct classes require a blank between their runs. The \(n\) named cells and \(k-1\) separators establish the lower bound. Putting the classes in any order, with one blank between consecutive runs, attains it.

**Both commands are correct if and only if**

\[
W\ge n+k-1\quad\text{and}\quad r\ge k.
\]

The construction uses a distinct pigment for each native class and a separate consecutive run for each class. Thus a native relation is made perceptible in two materially different ways, and the effects of the two physical operations agree.

The exact number of drawings correct under both is

\[
k!\left(\prod_{C\in\Pi}|C|!\right)
\frac{r!}{(r-k)!}\binom{W-n+1}{k},
\]

with value zero when either feasibility inequality fails. The factors count class order, name order within each class, injective pigment assignment, and distribution of blank cells after reserving one separator between successive classes. The implementation checks this independently derived count against its exhaustive action calculations.

### 3.2 Best attainable alternate-command loss

Assume both commands are available, the primary must be correct on every seed, the seed is uniform, and the alternate-command probability is \(p\).

If \(W<n\), no drawing meets the addressability contract. Otherwise:

**Case A: enough pigments, \(r\ge k\).** A correct pigment primary exists. If \(g\ge k-1\), use the construction above and obtain zero loss. If \(0\le g<k-1\), the exact optimum is

\[
R_{\min}=p\,\frac{\sum_{i=1}^{k-g}n_i}{n}.
\]

To attain it, give each class a distinct pigment. Give each of the \(g\) largest classes a run separated from every other class. Put all remaining classes together in one foreground run. Exactly \(g\) blanks suffice. Foreground selection is wrong precisely on the names in that mixed run.

For the lower bound, \(g\) blanks permit at most \(g+1\) nonempty foreground runs. Because fewer than \(k\) runs are possible, at least one run fails to equal a native class. At most \(g\) classes can therefore have correct foreground selection. Correctness for a class is all-or-none: every member must belong to that one maximal run, and no other name may belong to it. Preserving the \(g\) largest classes maximizes the number of seeds with correct alternate selection. The stated construction attains this maximum.

**Case B: too few pigments, \(r<k\).** A pigment primary is impossible. If \(g<k-1\), a foreground primary is impossible too, so no allowed primary meets the one-command task. If \(g\ge k-1\), the exact optimum is

\[
R_{\min}=p\,\frac{\sum_{i=1}^{k-r+1}n_i}{n}.
\]

Arrange every class as a separate run. Give private pigments to the \(r-1\) largest classes, and use the remaining pigment on all other classes. Foreground selection is the primary.

For the lower bound, a class can have correct pigment selection only if it is monochromatic and its pigment appears in no other class. At most \(r-1\) classes can have such private pigments: the remaining nonempty classes still require a pigment. Assigning private pigments to the largest classes maximizes the number of correct alternate selections. Using several pigments within one class cannot improve this bound, because then no seed of that class selects the whole class by pigment.

These constructions require sorting the classes by size and writing their names and pigments. They do not require factorial search. Exhaustive enumeration remains an independent check for small instances. Under nonuniform seed probabilities, replace each class size in the optimization by the total probability of its members; the same all-or-none arguments apply. Without a query distribution, retain the per-seed outcomes instead of asserting an expected loss.

### 3.3 Changes of source, action, and resource

| Change to initial brief | Derived consequence |
|---|---|
| Replace the partition by \(\{\{a,d\},\{b,c\}\}\) | The five-cell construction groups \(a,d\) and \(b,c\); pigment meanings and name positions change. |
| Replace it by one class | All four names occupy one contiguous monochromatic run; a gap has no job. |
| Permit only pigment selection | Two classes need width four and two pigments; no separator is required. |
| Permit only foreground selection | Two classes need width five; pigment assignments have no effect on this task. |
| Use classes \(\{a,b\},\{c\},\{d\}\) with two pigments | The first feasible width is six, foreground is the primary, and the least uniform-seed loss is \(p/2\). |
| Give those three classes three pigments | A pigment primary becomes feasible at width four. Its optimum losses at widths four, five, and six are respectively \(p,p/2,0\). |

The two-pigment three-class obstruction is an obstruction in this specified field and command language. It is not an impossibility for all diagrams. Adding a third distinguishable pigment at width at least six removes it; permitting only foreground selection removes the alternate-pigment failure; an operation comparing multi-cell patterns changes the coding capacity again. Each change has a declared resource or action cost.

The program budget also matters. With four singleton classes, three pigments, and six cells, place red \(a\) at 0, red \(b\) at 2, blue \(c\) at 4, and green \(d\) at 5. Foreground selection works for \(a,b\); pigment selection works for \(c,d\). Neither command works for every query, but a query-dependent dispatch rule does. Thus removing the one-command teaching restriction enlarges feasibility. This example prevents the uniform-primary bounds from being mistaken for a limit on every possible reader program.

## 4. Endpoint correspondence and actual history

The endpoint control uses the native map

\[
f(A)=1,\qquad f(B)=2.
\]

Consider a fixed canvas \([0,5]\times[-2,4]\). Draw two polylines:

\[
\begin{aligned}
P_A&=((0,0),(1,0),(2,2),(3,2),(4,0),(5,0)),\\
P_B&=((0,2),(1,2),(2,0),(3,0),(4,2),(5,2)).
\end{aligned}
\]

They meet at \((3/2,1)\) and \((7/2,1)\). Their endpoints give the native map. A deliberate reading follows the straight continuation of the same trajectory at each intersection; distinguishable pigments can provide an additional identity check.

A second drawing uses

\[
\begin{aligned}
Q_A&=((0,0),(1,0),(2,-2),(3,-2),(4,0),(5,0)),\\
Q_B&=((0,2),(1,2),(2,4),(3,4),(4,2),(5,2)).
\end{aligned}
\]

These trajectories do not meet. Each of the four prescribed paths has five segments, length

\[
\ell=3+2\sqrt5,
\]

and the same sequence of absolute turn angles. Total stroke length, endpoint positions, and allocated canvas are matched. Occupied vertical extent differs and is reported as a separate cost.

For the use “start at the queried native source and trace the prescribed path to its terminal,” each drawing permits one uninterrupted correct trace. Zero traces cannot perform that required act. The minimum gesture count is therefore one on both. For a bare endpoint-name lookup with additional operations, a separate uniform reader calculation is required; the trace proof does not assert optimal elapsed time for every such lookup. If a family of unknown endpoint maps is needed, retain the paths and place the terminal names according to the map; the same reader rule works across that family.

The generic physical continuation relation also admits either outgoing stroke at an intersection. Starting from \(A\), there are four left-to-right branch histories in the crossed drawing. Two terminate at the forbidden native answer \(2\). The separated drawing has no such alternative terminal.

With independent switching probabilities \(q_1,q_2\),

\[
R_P=q_1(1-q_2)+(1-q_1)q_2,
\qquad R_Q=0.
\]

At \(q_1=q_2=1/4\), this is \(3/8\) versus zero. This is a consequence of a stipulated controller and the native endpoint check. Mere existence of the two intersections would not establish the loss. In particular, switching at both intersections gives the correct endpoint; a per-crossing penalty cannot express that fact.

Now change the native use to the actual history

\[
(A,B)\longrightarrow(B,A)\longrightarrow(A,B).
\]

The two order reversals are evidence the task now requires. Reading horizontal position as event order and vertical order as lane order, the crossed drawing supplies both reversals; the separated drawing does not. Erasing them preserves the endpoint permutation and destroys history evidence.

Nothing makes literal planar intersections universally necessary. The same history can be drawn as a chronological token table:

| Time | Lane 1 | Lane 2 |
|---|---|---|
| 0 | A | B |
| 1 | B | A |
| 2 | A | B |

Its convention uses position in a table, repeated token identity, and temporal order. Its action costs must be computed using the same permitted operations. It restores the native distinction without trajectory intersections and does not preserve an uninterrupted tracing action for free.

Likewise, if reversed terminal order forces two continuous planar paths to meet, an equality-of-stamps convention may encode the endpoint pairing without paths. For continuous graphs \(y_A(t),y_B(t)\) with opposite endpoint orders, \(y_A-y_B\) changes sign, proving that a meeting is unavoidable in that path convention. Equal generated stamps attached to paired terminals avoid that convention, at the cost of stamp inspection and comparison. A negative result about planar paths is not a negative result about all graphical conventions.

## 5. Wire-free subdivisions: equality, dependence, and action

Let each of two rows be a subdivision of an interval of length three. The cut positions are \(x,y\in\{1,2\}\). The coverage evidence is

\[
x+(3-x)=3,\qquad y+(3-y)=3.
\]

Compare two native laws:

\[
\Omega_{\rm ind}=\{1,2\}^2,
\qquad
\Omega_{\rm lock}=\{(1,1),(2,2)\}.
\]

Use the same displayed state \((1,1)\). Three native questions differ:

| Native statement | Independent law | Locked law |
|---|---:|---:|
| The two coordinates are equal in this state | true | true |
| The laws force equality in every state | false | true |
| One cut can change while the other stays fixed | true | false |

The state \((2,1)\) is an explicit counterexample to forced equality under the independent law. The two row boundaries remain distinct native boundaries even under the locked law. Equality of coordinates is not identity of boundaries.

### 5.1 Drawings derived from a physical continuation operation

Fill the part before each cut with pigment 0 and the remainder with pigment 1. No wires are drawn. When the two rows touch, the two pigment interfaces form one uninterrupted straight interface. A blank band above the calibrated separation threshold breaks that interface into two selectable traces. The cut coordinates remain equal after the separation, so the true equality in this state is preserved.

Use the generic operation “follow the uninterrupted straight interface with this ordered pair of pigments.” It does not follow the outer frames: those are interfaces with the background pigment, not this ordered pair. This rule can be applied to any raster. It is not a supplied seam detector or a judgement about the source.

The operation returns both row cuts in the joined drawing and just the seeded row cut in the separated drawing. That is the extra relation discovered from the physical action.

### 5.2 A native action makes the consequence exact

Define native elementary edits explicitly. Under the independent law they toggle exactly one coordinate; under the locked law they toggle both coordinates. This choice specifies the unit of editing: a two-step composition of independent edits is not a single elementary edit.

The use asks for an admissible elementary edit affecting a named row, together with the row's coverage evidence. The physical resources allow a local single-row cut selection, full uninterrupted-interface selection, and union of successive selections. A local cut selection is available in both layouts. For independent cuts it gives a correct elementary edit in one action; zero actions cannot select a cut. Thus the best intended edit-selection cost is exactly one in both drawings.

Suppose the reader chooses full-interface selection instead with probability \(p\). In the joined independent drawing it selects both cuts and proposes a native-forbidden elementary edit. In the separated independent drawing it selects only the requested cut and is correct. The conditional extra-edit loss is \(p\) versus zero, at matched best intended selection cost. The per-row coverage proof remains valid in both.

Under the locked law, selecting both cuts is useful. The joined interface obtains the required joint selection in one action. With separated interfaces and only these cut-selection operations, two selections and their union are needed. If a new one-step lasso or global tagged-set selection is permitted, this cost distinction can disappear. The rule about available actions therefore changes the derived design preference.

This model does not infer necessary equality merely from alignment. It verifies an actual selected edit set against the native transition relation. A separate claim that viewers spontaneously interpret an uninterrupted seam as one parameter would require observations. If a conditional semantic-transfer rule is used instead, it must be stated explicitly and tested against the same native countermodel.

The gap solves the interface-selection problem; it does not eliminate every imaginable reading. The still-visible equality is true in the displayed state. Claiming a theorem from that one equality remains unjustified without a rule covering all native states. Merely choosing unequal sample cuts would replace an unwarranted universal equality with an equally unwarranted universal inequality.

A picture encoding only the numerical state \((1,1)\) cannot distinguish these laws. To communicate the law, the generated convention must also encode dependence—for example through the connected-interface selection rule, parameter labels, or a complete finite transition display. Otherwise the law must already be supplied to the reader.

## 6. The general bounded joint-synthesis procedure

### 6.1 Physical search space

Let a device have \(m\) finite sites and a finite physical alphabet \(\Sigma\). All assignments in \(\Sigma^m\), subject only to independent device constraints, are candidate inscriptions. Include all allowed pages, animation states, labels, legends, and teaching messages in the resource bound. This is a primitive physical space, not a list of wire, matrix, area, or stamp renderers.

Use a finite instruction alphabet for reader programs: operate, branch on an observation, store a bounded value, combine selected sets, and return a typed answer or act. Programs may contain native literal names and query identifiers. Bounds on program length, memory, and actions make their enumeration finite. Annotation assignments and encoder tables are enumerated as well.

An arbitrary answer code is admissible only if the use permits it and its convention, acquisition, and preparation costs are charged. A requirement to return visible incidence evidence or perform a selection is not met by a correct answer bit alone.

### 6.2 Intended correctness and minimum cost

For each candidate, verify all required readings over all native states and sensor uncertainty admitted by the model. Reader choices depend only on the query, learned convention, and observations. They cannot depend on an unobserved native state.

If a transcript leaves the native states in a belief set \(B\), a returned witness \(z\) is valid only if

\[
\exists z\;\forall x\in B:\ V(x,q,z).
\]

Using \(\forall x\exists z\) would let a reader return different evidence for indistinguishable states. Exhaustive finite-policy search computes the minimum intended cost under the declared memory and action bounds. If no correct policy exists, the candidate is inadequate.

Deliberate reading and the alternative-execution model are separate. A calibrated command can be deliberately chosen correctly even when a stipulated lapse model sometimes chooses a different command. The latter does not retroactively change the former's minimum correct cost.

### 6.3 Discovering extra relations

Run every admitted bounded physical execution, including the optional operations or generic deviations specified by the reader model. Each yields a record consisting of its starting query or seed, observations, resource use, and selected names, returned answer, or proposed native edit.

For a readout \(c\), compute its semantic preimage

\[
\Omega_c=\{x\in\Omega:\text{the candidate can produce readout }c\text{ on }x\}.
\]

Retain exactly the context actually available to the reader. An exact readout and a Boolean assertion that some relation holds can have different preimages. A native proposition \(\varphi\) is warranted by the readout exactly when

\[
\forall x\in\Omega_c:\varphi(x).
\]

For a proposed answer or edit, evaluate its native validity directly. Also distinguish truth at \(x_0\), truth over \(\Omega_c\), and entailment by the full laws \(\Omega\). These answer different questions.

The procedure does not assign every imaginable semantic interpretation to every physical feature. Claims arise from the generated convention, its typed native outputs, and explicit generic transfer rules. Without such a rule, a physical coincidence remains a physical coincidence. Arbitrarily interpreting the same mark as every possible false sentence would make all diagrams equally bad and would not model any reading act.

The extra relation can consequently be:

- additional valid evidence for a requested secondary question;
- a true state-specific fact with no promised secondary use;
- an unsupported answer or prohibited native act;
- an alternative operation that consumes time, a selection slot, or memory required elsewhere;
- a physically available relation with no established consequence.

Only the third and fourth categories entail a disadvantage once the associated behavior or guarantee is specified. The last category is recorded without a fabricated penalty.

### 6.4 Comparison

For each adequate candidate, record a vector such as

\[
(C^*,R,\text{allocated space},\text{ink},\text{training},
\text{design computation},\text{secondary evidence}).
\]

Here \(R\) is expected native loss under a stated controller, worst-case loss under a required adversarial model, or a vector of per-query losses. Secondary evidence is compared by inclusion or by a task-supplied value; there is no assumed universal importance of an additional true fact.

All metric values and their comparison orders must admit terminating exact comparison; rational probabilities and costs, exact algebraic numbers, and inclusion of finite evidence sets suffice. Arbitrary computable real scores would not supply this requirement. Keep all nondominated vectors with actual witnessing designs. For equal vectors, retain ties or use an explicitly arbitrary deterministic order to choose a display. If costs conflict and the brief gives no exchange rate, return the incomparable designs. Do not combine the best space from one drawing with the best error rate from another and report the combination as attainable.

An empty page is excluded whenever it fails native adequacy or the required physical act. A useful additional cue is preserved when removing it loses required evidence or increases a relevant cost. There is no “one incidental relation, one unit of distraction” term.

### 6.5 Finite synthesis theorem

**Theorem.** Under finite physical, annotation, teaching, memory, and execution bounds; an effectively finite native family; decidable native verification; an effective finite reader model; and exactly decidable metric comparisons, the preceding procedure terminates. Every returned candidate is adequate. Every reported extra reading has a physical execution witness. Every native warrant statement is decidable. The returned designs realize exactly the nondominated attainable vectors in the declared search space.

**Proof.** There are finitely many inscriptions, name assignments, encoder tables, instruction strings, finite reader programs, and bounded executions. Native verification terminates by assumption. Exhaustively enumerate those candidates, calculate their observations and native effects, reject failures, and evaluate their metric vectors. Delete a vector exactly when another attainable vector dominates it. Finiteness proves termination. The verification steps prove soundness. Every admissible candidate occurs in the enumeration, proving completeness relative to the bounds. The same enumeration retains all tied designs. ∎

This theorem does not promise that the full search is practical. A search restricted to a grammar or interrupted at a finite spent computation budget must report that restriction. The strip theorem supplies an efficient complete construction in a recognizable nontrivial scope; it is not presented as an implementation of arbitrary raster synthesis.

## 7. Fair comparisons with the three baselines

### 7.1 Drawing directly for the intended task

A direct designer can choose the safe drawing immediately. There is no theorem that the joint procedure must beat that designer or use less effort. The demonstrated difference is the guarantee: the procedure derives and validates secondary physical outputs instead of checking only the prescribed one.

For the four-name source, the compact and separated pigment conventions are both correct. The direct-task specification alone does not choose between them. The alternate-command model gives a strict reliability distinction.

### 7.2 Optimizing the best intended reading alone

Suppose both methods may consider the same fully evaluated finite set \(\mathcal D\). Let

\[
\mathcal D^*=\operatorname*{arg\,min}_{D\in\mathcal D} C^*(D).
\]

Choosing a member of \(\mathcal D^*\) that minimizes a justified secondary loss preserves the primary optimum and weakly improves that secondary coordinate relative to any other member. The strip and trajectory controls make this strict for specified choices.

This is a selection result, not a theorem of superior reasoning power. A task-only optimizer may choose the same design by its tie rule. It can be given the same secondary objective and then becomes the same optimization problem.

### 7.3 Auditing a supplied picture over legal redraws

A supplied-picture audit searches a prescribed set \(\mathcal D_0\). Joint synthesis searches a set \(\mathcal D\) that can include different registrations, conventions, and physical encodings. When \(\mathcal D_0\subseteq\mathcal D\), every audited candidate remains available, but strict improvement requires a witness.

There is one here. At fixed width five, suppose the supplied pigment drawing must retain the order \(a,b,c,d\). All native pairs are interleaved. No placement of blanks makes foreground selection return \(\{a,c\}\) or \(\{b,d\}\): any connected run reaching both members includes an intervening name from the other class. Even if enough blanks isolate individual names, a singleton is not a two-name class. The alternate command is wrong for every seed. Reassigning addresses to \(a,c,\text{blank},b,d\), which is allowed by the original native brief but forbidden by that redraw rule, gives zero loss. If the auditor is also allowed to invent this assignment and convention, it has acquired the relevant joint search space and can reach the same result.

### 7.4 Preparation is not free

Use the same calibrated reader operations, labels, training allowance, source knowledge, and allowed design-computation budget for all comparisons. The actual five-cell examples match the reader resources and primary convention. Their entire finite search fits one common preparation budget.

In the exhaustive seven-cell calculation, evaluating the two commands for four seeds uses eight command/seed effect calculations per raw drawing, hence 107,520 such calculations. An exhaustive baseline already evaluating both possible primary conventions may already possess these effects. In that implementation the extra guarantee need not require another physical simulation; it requires retaining and checking the nonprimary outcomes. A baseline that checks only one primary would save some preparation work and would not obtain that guarantee.

For general bounded executions the audit can require exponentially many traces, and enlarging the convention space can enlarge search further. Under the same small *spent* computation budget, there is no uniform dominance theorem: additional auditing can leave fewer candidates examined. Report the actual candidate set and computation bound, rather than asserting that invention is free.

## 8. Limits, with the best attainable response

### 8.1 Native distinctions

The endpoint map of a two-swap history is the identity. If the intended use requires the two actual swaps, an endpoint-only encoding loses required evidence. The remedy is to encode the history—through trajectories, a chronological table, or another verified convention. No optimization over endpoint data can recover distinctions that were deliberately omitted.

For the subdivision laws, the displayed equal coordinates do not determine whether equality is forced. A countermodel or an encoded transition law settles that question. Without the law, a designer must preserve both possible interpretations or ask which native system is intended; inventing a graphical convention cannot determine a missing mathematical premise.

### 8.2 Physical limits across every convention in a bounded channel

Let \(K\) mutually incompatible native answer profiles have to be communicated. Suppose the complete allowed channel—including source-dependent legends, supplementary pages, and prior teaching—has at most \(M\) distinguishable complete messages. If \(K>M\), no encoding and reader can answer every profile correctly.

**Proof.** Two incompatible native profiles must produce the same distinguishable message. A reader with that message and the same query cannot choose different answers for the two profiles, so at least one answer fails. ∎

For a concrete limit, three binary cells with a source-independent fixed convention offer at most eight messages. They cannot communicate one of nine arbitrary native values exactly. With a uniform source, deterministic encoding and decoding can correctly recover at most eight of the nine values; eight correct values are attainable by assigning separate words to eight values and merging the ninth with one of them. Thus \(8/9\) is the best average exact-recovery rate under that relaxed requirement. A fourth binary cell gives sixteen messages and permits exact recovery. This bound concerns the full channel, not a specific renderer.

Sub-resolution gaps have no effect if the stated device maps them to the same observation. If the only proposed repair is such a gap, it cannot change a reader's policy or evidence. A resolvable separator, an additional distinguishable signal, or a different operation is needed. Charge the change explicitly.

### 8.3 Insufficient reader evidence

Physical availability and native error are established by the constructions. The probability that a person chooses a competing continuation or selection is not determined by those facts.

Two reader populations can obey the same physical capability assumptions but use different policies: one always follows the taught rule, while another sometimes uses the alternative command. They can give different empirical rankings to the same drawings. Therefore those capability assumptions alone do not identify a human error rate or attention ranking.

The deliverable is consequently the conditional guarantee for all specified values of \(p\), or an exact set of outcomes when no policy is specified. To establish a human claim, observe the relevant act: terminal chosen, class selected, admissible edit proposed, or distinction between equality-now and forced equality. Keep instruction, source, canvas, and the intended-task control matched; record training and acquisition costs separately. Do not substitute a count of features for those observations.

## 9. How an independent designer uses the handoff

For the implemented scope, provide only the native partition, canvas width, pigment count, available commands, and optional controller parameter. The output includes the name addresses, pigments, primary convention, alternative native returns, exact optimum, and checks. No seed drawing, specialized cue test, or desired visual arrangement is accepted as input.

A fresh five-name brief is executable without modifying the code:

```sh
python3 token_synthesis.py \
  --partition '[["u","w"],["v"],["x","y"]]' \
  --widths 5,7 \
  --pigments 3 \
  --actions pigment,flood \
  --p 1/3 \
  --output fresh-five.json
```

The exact frontier is width five with loss \(1/3\), and width seven with loss zero. Both select the required class in one intended action and use five occupied cells. The different native names and class sizes require new assignments; the algorithm receives no finished convention for them.

The same fresh input produces a finished SVG directly by running `build_gallery.py` with `--partition`, `--widths`, `--pigments`, `--p`, and `--output-dir fresh`. It writes `fresh/new-diagrams.svg` and the complete native checks in `fresh/new-designs.json`. The package also includes the already generated `fresh-five.svg`. No plotting code or graphical choices remain for the recipient to supply.

The constructive mode applies the proved formulas without exhaustive enumeration. The default demonstration runs exhaustive checks on the small cases and compares them with the constructive optima. `geometric_controls.py` independently checks the trajectory and native subdivision controls and produces their figures. `build_gallery.py` assembles the finished figures and a self-contained interactive replay. The saved JSON files state every selected set and score used in the report. The gallery's own JavaScript passed 64 physical-return checks, eight route-history checks, and 24 edit-selection checks using Node and a minimal DOM adapter. This verifies script behavior, not browser layout; the static SVG figures were rendered and inspected separately.

The general procedure can be applied to another effectively finite subject by supplying its native verifier and independent physical operation model. That work specifies the source and reader resources; it does not specify which physical marks denote which native relations. Those meanings and arrangements remain synthesis outputs.

## 10. Relation to the linked work

The exact linked revisions make the distinction explicit. [Q129](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q129.md) receives wire/rectangle constructors and a geometric feature grammar. [Q180](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q180.md) derives effects from physical actions but receives mark registration and legal redraws. The [diagram-quality discussion](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/docs/domain-problems/diagram-quality.md) separates native warrant, intended reading, and conditional or empirical cost. The construction here additionally synthesizes registration, pigment assignment, arrangement, and primary reading rule from blank physical sites.

There are established precedents for separating graphical expressiveness from effectiveness: Mackinlay's [1986 paper](https://doi.org/10.1145/22949.22950) does so for automatic presentation design. In the authors' description of [Penrose](https://penrose.cs.cmu.edu/siggraph20), users define the mapping from mathematics to graphics in a constraint language and the system optimizes the resulting drawings. [Draco](https://idl.uw.edu/papers/draco) encodes visualization knowledge as constraints and can learn preference weights from experimental data. Those descriptions motivate comparison but do not establish the new theorems in this report, which are proved above and checked by the supplied programs.

## 11. Requirement closure

| Requirement in the request | Resolution |
|---|---|
| Start from native mathematics and use | Partition input and native verifiers; no depiction input. |
| Invent marks, arrangement, and convention together | Exhaustive assignment/primary search and the constructive partition theorem. |
| Derive extra available relationships | Execute the same source-independent physical operations and inspect their native effects. |
| Decide whether they deserve attention | Native truth, law entailment, secondary use, and action/resource consequences are separate checks. |
| Matched best intended cost with demonstrable extra harm | Strip: one action on both, loss \(p\) versus zero. Trajectories: one prescribed trace, matched length, conditional loss \(3/8\) versus zero. Independent cuts: one intended edit selection, competing joined-interface edit fails. |
| Preserve useful conspicuous evidence | Actual two-swap history; joint edit under the locked law; one-class grouping. |
| Include materially different perceptual relations | Pigment equality, foreground adjacency, path continuation, filled-region interfaces, and temporal token position. |
| Fresh-source handoff | Complete CLI and constructive mode; five-name example and native replay. |
| Changes of source law, use, or action | Partition changes, pigment/flood availability, endpoint/history use, independent/locked edits. |
| Ties and incomparable designs | Explicit Pareto comparison and arbitrary display tie rule. |
| Fair baseline and preparation comparison | Same physical model, matched resources, candidate-set inclusion, and counted search work. |
| Distinguish native, physical, and reader limits | History information loss, complete-channel capacity bound, and reader-policy nonidentification. |
| Do not overclaim a one-medium impossibility | Strip bounds remain local; stamps, temporal tables, and changed channels give explicit alternatives. |

Within the stated finite scope, no construction, native check, cost comparison, or requested control is left as a proposed future step. The empirical claim is deliberately limited to what the stated controller establishes; no unobserved human behavior is asserted.
