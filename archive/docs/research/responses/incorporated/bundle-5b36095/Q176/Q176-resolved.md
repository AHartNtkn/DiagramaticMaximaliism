# Q176 resolved — Deriving evidence about a possibly shared origin

## Result and scope

The necessary evidence is determined by **native production, permitted observations, the time at which access expires, and the future work**. It is not determined by the separate pictures or by a general instruction to identify equal labels.

This report supplies:

1. An exact finite synthesis criterion whose inputs are native operations, access rules and tasks. Joint histories, task distinctions, questions, marks and recovery programs are derived outputs.
2. A construction for restrictions and reversals of live arrays, including reference copying, value cloning and frozen snapshots. It derives a common restriction from the actual construction steps.
3. A construction for an edit-sensitive native quotient. Independent authors optimally retain three bits for arbitrary future cuts and writes. A fixed shorter task needs two independent bits, or one published answer bit after an authorized joint inspection. All claims have explicit access and timing conditions.
4. Indistinguishable-history failures, attainable repairs, a globally consistent treatment of a third drawing, and an undecidability boundary for arbitrary computable native descriptions.

All correctness claims are deterministic and exact. Bit bounds use fixed-width messages with a public schema and fixed roles. Costs for source access, private memory, capabilities, public descriptions and native execution are separate. No claim about human visual search is made. The accompanying programs are complete and use the Python standard library.

## 1. What is specified before any correspondences are known

### 1.1 The native input

Specify a native machine by its initial configurations and transition rules. A configuration records the allocated records, references, data, outstanding capabilities, construction phase and task state. An operation specifies:

- who can invoke it and during which phase;
- its precondition and effect on native state;
- exactly what the caller receives;
- what other participants observe, if anything;
- its acquisition, execution and communication costs.

The machine's private reference names are not automatically visible names. A local handle can authorize an operation without exposing the identity of the record to which it resolves. The public specification may describe the allocator while the participants remain unable to inspect its private allocation table.

Production must distinguish the following laws.

| Native operation | Required semantic distinction |
|---|---|
| Allocate | Create a distinct stored record, even when its value equals another record's value. |
| Copy a reference | Create another reference resolving to the same stored record. |
| Clone a value | Allocate a distinct record initialized from the current value. |
| Restrict a live view | Retain a map from local positions to the referenced native positions. |
| Transform a view | Specify the position/value map and the native effects, if any, of writing through it. An inverse write is not assumed to exist. |
| Make a snapshot | Store values at a stated phase; subsequent edits of the original do not change them. |
| Revisit | Invoke an operation on an original through a still-valid capability. A printed identifier alone need not grant this capability. |
| Revise or redirect | Specify whether an edit mutates a record, allocates a replacement, or changes which record a reference resolves to. |

These are laws about operations, not a supplied matching between exported positions. Sections 5 and 6 instantiate them without supplying the relation the reader eventually needs.

Separately specify each promised task as a finite command/response specification or a task monitor. It includes the required native mutations, allowed observations, and the native acceptance predicate for a returned value or witness. A task requiring an actual mutation cannot be satisfied merely by predicting what would happen. A task requiring a native witness cannot be satisfied by returning an inaccessible private reference name.

### 1.2 Access is part of the problem

For each participant, declare its initial handles, available inspections, private working memory, writable marks and permitted communications. Specify when source access ends, which capabilities survive, and which later native replies remain available. A refusal or failed operation is information only if the interface explicitly makes it observable. Timing and message length are also observations if the contract exposes them.

For the concrete constructions below, the source is unchanged between inspection and export. After export, edits are serialized and consist exactly of the acknowledged commands in the declared script. There are no unreported external edits. A deployment allowing such edits must add their transitions to the model. A version mismatch can reveal that evidence is stale, but does not by itself reconstruct the new native state.

Independent local descriptions cannot establish how their sources are coupled. Two interfaces both returning zero admit both one allocated switch referenced twice and two distinct allocated switches. The missing allocation/copying laws must therefore be supplied. Requiring those laws is not requiring the finished correspondence relation: running the laws generates that relation and its alternatives.

### 1.3 Generate, do not assume, the joint histories

Execute the production rules with every permitted hidden choice, including allocation, copying, restriction and redirection choices. Respect the access schedule. A reachable derivation is a native history \(h\). For a finite instance this derives a finite set \(H\); no list of joint readings is an input.

For a selected acquisition procedure, let \(O_i(h)\) be exactly what author \(i\) could observe. An exported message has the form

\[
e_i(O_i(h)).
\]

The compiler may inspect the specification and reason about all histories. Its generated author program may not inspect the actual hidden history. It must make the same choice whenever its own retained state and incoming observations are the same. In particular, the compiler cannot decide which encoder to use by looking at the runtime origin that the author was forbidden to inspect.

## 2. Exact applicability and synthesis criteria

### 2.1 Static terminal tasks

Fix legal acquisition procedures, a finite effectively enumerated task set, and a finite effectively enumerated return alphabet with decidable native acceptance. Let \(X_i=O_i(H)\), and choose finite message functions \(e_i:X_i\to M_i\). For received marks \(m=(m_1,\ldots,m_k)\), derive

\[
H_m=\{h\in H:\ e_i(O_i(h))=m_i\text{ for every }i\}.
\tag{1}
\]

Let \(W(h,q)\) be the set of acceptable returned answers for task \(q\) in history \(h\). At this terminal stage, an answer encoding must already denote a returnable native answer or witness; missing recovery operations belong in the operational problem of §2.3.

**Theorem 1 — exact static criterion.** The messages admit a correct reader precisely when

\[
\forall m\text{ with }H_m\ne\varnothing,\ \forall q,
\qquad \bigcap_{h\in H_m}W(h,q)\ne\varnothing.
\tag{2}
\]

**Proof.** The reader receives the same \(m,q\) in every history in \(H_m\). Its answer must consequently be acceptable in every one of them. Conversely, for each reachable \(m,q\), choose one answer in the nonempty intersection. The finite table of those choices is a correct reader. ∎

Here every task in the stated task set is a promised request in every candidate history. If request availability depends on history, receiving \(q\) is itself evidence: replace \(H_m\) by \(H_{m,q}=\{h\in H_m:q\text{ is an allowed request in }h\}\), and apply the criterion to its nonempty classes. The operational construction incorporates this restriction in the task-request transition.

For a unique answer \(F(h,q)\), (2) says that \(F(-,q)\) is constant on each message class. Thus an origin distinction may be forgotten precisely when the forgotten distinctions do not change any promised answer. This is a task-relative claim; it does not prove native reference identity.

There is a constructive optimization procedure. Enumerate the partitions of each finite \(X_i\). A partition with \(r_i\) nonempty classes needs exactly \(\lceil\log_2 r_i\rceil\) fixed-width bits. Test (2) for each tuple of partitions and retain the feasible choices with minimum declared cost. This enumerates all deterministic message functions up to renaming their messages. The implementation performs this search for the native graph in §6.

Sending the complete legal observation \(O_i(h)\) is the finest available encoding. Therefore, with those acquisition procedures and no additional reader observations, **unlimited mark length succeeds if and only if the classes of the full tuple \((O_i(h))_i\) satisfy (2)**. No encoding improvement repairs a fact absent from all these observations.

### 2.2 Why pairwise tests do not characterize witness tasks

For a unique answer, two histories in one message class with different answers refute the encoding. A general witness task can require a larger obstruction:

\[
W_1=\{a,b\},\qquad W_2=\{b,c\},\qquad W_3=\{a,c\}.
\]

Every two sets intersect, but their total intersection is empty. Thus a complete solver must check the entire retained family. For constrained interactive protocols, a failure can require a branching adversarial execution. There need not be one pair that refutes every possible protocol. The switch and graph failures below do have the requested two-history certificates.

### 2.3 Changes, questions and native recovery

Let \(B\) be the set of complete configurations consistent with the entire transcript. Include the pending task state, persistent construction choices needed by future joins, and participant controller states when future messages depend on them. The transition relation incorporates any permitted hidden environmental steps between visible observations. For a permitted operation \(a\) and received reply \(o\), update

\[
B[a,o]=\{s':\exists s\in B,\ s\xrightarrow{a/o}s'\}.
\tag{3}
\]

An operation chosen without learning the actual state must be legal in every state in \(B\), unless illegal invocation has an explicitly specified result and is permitted by the task. All possible replies and all permitted environmental choices must be handled.

With a finite remaining action budget, a belief is winning exactly when the reader can either return a native answer accepted in all its states after satisfying the pending obligations, or choose an affordable permitted operation such that every resulting observation branch is winning. Required future task choices are universal branches. Reader choices are existential branches. A demanded write remains an obligation until the actual native write succeeds.

This recursion derives a question as a program of native inspections. It does not add a primitive named “tell me the missing overlap.” Reading a parent handle, a restriction parameter or an actual link slot can be legal primitive inspections; whether and when to combine them into a useful question is synthesized. If the requisite primitive access has expired, the corresponding branch is absent.

For a native witness, the strategy also performs the permitted resolution, construction or selection operations necessary to return it. A proof that a witness exists is not a substitute for this recovery phase. The array construction derives common positions and updated values after a declared, acknowledged native write. Its reader does not itself invoke that write. The graph construction supplies the complete reader-driven procedure: it requests actual native cuts and writes and derives the live scalar answer from the acknowledged edit sequence.

### 2.4 The finite completeness theorem

**Theorem 2 — bounded operational synthesis.** Suppose the native state and operation/observation alphabets are finite and effectively specified; production, communication and response phases have explicit finite action bounds; message, task-request and returned-answer/witness alphabets are finite and effectively enumerated; private-memory bounds are finite; and the task acceptance test is decidable. Then existence of an authorized exact authoring-and-reading protocol within these bounds is decidable. For a declared finite controller format and costs computable from its tables and runs, its attainable cost vectors can be enumerated exactly.

**Construction.** Enumerate finite local controllers within the memory and message bounds. A controller's outputs depend only on its current private state, its current authorized observation and received messages. Enumerate their native executions under the specified schedule. Reject any controller tuple with an unauthorized action, exceeded budget, unmet required mutation, missed response deadline or incorrect native return. For each accepted tuple, calculate the costs on all reachable executions. Select a minimum under a supplied cost order, or retain the Pareto set.

**Proof.** There are finitely many controller tables and finitely many bounded executions of each. Every enumerated successful controller is legal and correct by the verification step. Every legal protocol within the specified memory, alphabet and action bounds has one of those finite controller tables, so is examined. ∎

This theorem does not make exhaustive search inexpensive. A public controller table also has a size; it cannot be treated as a free place to store runtime data. Public-description optimization here is over the declared finite controller format, not arbitrary compressed source programs. If a convenient proof uses full local observation histories, charge their storage or use the bounded controllers above instead. The belief recurrence itself assumes enough reader memory to retain its beliefs; smaller-memory implementations require the controller search.

For a finite native machine and fixed finite controller bounds, verification also extends to arbitrarily many requests: check the reachable product graph for bad returns, deadlocks with a pending response, and cycles that indefinitely postpone a required response. This uses universal-path semantics, atomic terminating native calls and the declared schedule, with no fairness exception. Introducing fairness would require checking the corresponding fair executions. The graph example has a simpler all-script invariant in §6.4. No finite-state claim is inferred merely from a finite program text; §10 proves the unrestricted boundary.

## 3. What can be treated as equal, and how joins compose

Three assertions must remain distinct:

1. **Known reference identity:** every retained native history resolves the two references to the same allocated record.
2. **Safe substitution for the promised work:** replacing one reference by the other preserves the legal operations, replies and required outcomes for every allowed continuation.
3. **An answer is already determined:** the current acceptance intersection is nonempty, despite unresolved reference identity.

Snapshot addition can satisfy the third assertion while the first two fail. For an edit-sensitive quotient, equality of current quotient classes can hold while substitution after a later split fails.

Each acquired mark imposes a predicate \(C_i\) on histories generated by the native laws. Assembly retains

\[
\{h\in H:C_A(h)\land C_B(h)\land C_C(h)\}.
\tag{4}
\]

The same \(h\) must satisfy all three predicates. Intersections are associative, commutative and idempotent. Selecting a different witness history for each pair is not this operation.

For example, each of the constraints \(A=B\), \(B=C\), \(A\ne C\) is feasible, and any two of them are feasible, but the conjunction is not. A stronger loss can arise even when every pair projection is unrestricted: native production chooses bits \(x,y\) and defines \(z=x\oplus y\). Every pair admits all four bit assignments, yet only triples satisfying \(x\oplus y\oplus z=0\) are generated. Pair projections erase that production law.

An exact symbolic formula over the construction choices is sufficient instead of an explicit list. Do not existentially forget a choice and later reintroduce a fresh independent choice with the same printed name. After edits, preserve the relation between the initial choices and their actual successors. A late initial export constrains the initial state, not whatever values the current edited state happens to have.

The concrete implementation keeps pairs `(birth_wires, current_state)`. An initial drawing filters `birth_wires`; each acknowledged edit updates `current_state` in every retained alternative. Its late-join test checks this distinction.

These formulas require a justified scope for their variables. The concrete graph uses one declared native session and fixed public port/slot roles. Arbitrarily pooling exports from unknown sessions would require additional observed session binding or retaining both same-session and different-session hypotheses. The schema string by itself does not establish that two independent native sessions are one session. The three-bit bound does not price arbitrary session identification.

## 4. The switch controls, including timing and live access

### 4.1 Native histories

Allocate a zero-valued switch \(x\). Either copy its reference into ports \(A,B\), or allocate a distinct zero-valued switch \(y\) and let \(B\) reference \(y\). The two displayed zeros and every isolated snapshot reading agree.

For the snapshot task, count the two exported positions with multiplicity: the sum is \(0+0=0\) in both histories. No overlap evidence is needed.

For the live task, execute `Set(A,1)` and return the native value at \(B\). With no other changes, the answer is one in the copied-reference history and zero in the distinct-record history. This distinguishes record identity from equality of displayed values.

### 4.2 Four different access contracts

| Surviving access | Correct procedure and evidence cost |
|---|---|
| Only independent snapshots | Snapshot sum uses zero provenance bits. A live edit of an original is not authorized or executable under this promise. |
| Native `Set(A,1)` and native `Read(B)` | Execute both operations. Zero provenance marks; pay the native write, read and retained routes. |
| Native `Set(A,1)`, no native `Read(B)`, and a pre-export comparator for this fixed pair | Read the two actual references while available, compare their resolved records, publish \([A=B]\), execute the later write, and answer with the bit. One retained bit; comparison acquisition is additional. |
| Native `Set(A,1)`, no native `Read(B)`, no observable identity/comparison information | Impossible. Both histories have the same complete accessible observations and write acknowledgment, but require different answers. |

The one-bit result presupposes a fixed known pair. If that comparison result circulates among many exports, its binding to its two argument positions must also be retained and charged. If the references may later be redirected without notice, the old equality bit no longer suffices.

The impossible case has two concrete repairs. Before export, grant a participant both native references in a context supporting reference comparison and record the result. Alternatively, preserve a capability to read \(B\) after the write. The former implements equality of actual resolved records; the latter implements the required native value query. Neither operation can be performed later by asking an author who retained only the zero snapshot.

### 4.3 Independent authors and arbitrary future pairings

Suppose source handles range over a common known set of size \(m\). Author A sees only \(x\); author B sees only \(y\). They cannot communicate before producing marks \(f(x),g(y)\). A later reader must determine equality for every ordered pair, without a live comparison or read.

If \(x\ne x'\) but \(f(x)=f(x')\), the input pairs \((x,x)\) and \((x',x)\) produce identical marks but opposite answers. Thus \(f\) is injective. The symmetric argument makes \(g\) injective. Consequently

\[
|M_A|\ge m,\quad |M_B|\ge m,
\qquad b_A,b_B\ge\lceil\log_2m\rceil.
\tag{5}
\]

Canonical handle codes attain both bounds. This is the deterministic simultaneous-message equality problem; the self-contained argument also fixes its precise timing assumptions. [FOZ]

The bound is on marks, not the total acquisition bill. Reading each common handle, writing its code and reading the code at assembly are paid operations. Public enumeration of the handle set is a public-description cost. If only author-local names exist, one cannot assume a common enumeration: renaming local handles leaves their observations unchanged in the shared and distinct histories, and arbitrary-length records of those names do not solve the problem.

## 5. A derived common restriction, with copies and transformations

### 5.1 Native laws

Allocate a mutable array as a list of distinct mutable cells. A live view selects an ordered list of references to those cells. `Alias` preserves the same cell references; `Slice(a,k)` selects positions \(a,\ldots,a+k-1\); `Reverse` reverses their order. `Clone` allocates fresh mutable cells with the selected current values. `Snapshot` freezes the selected current values and denies writes. Native writing through a live view mutates the referenced cell; subsequent live reads follow that reference again.

At authoring time, one access variant exposes the construction records: operation kind, parent view, slice parameters and the allocated base tag. These inspections are paid. The poorer variant exposes only current values and a local view handle. Both variants display the same zeros in the example.

### 5.2 Evidence derived by induction on production

For slicing and reversal of a live base, derive a certificate

\[
(r,p,s,k),\qquad f(j)=p+s j,\quad 0\le j<k,
\tag{6}
\]

where \(r\) is the observed base-allocation key (tag and allocation generation), \(k\) the view length and \(s\in\{-1,1\}\). A generation distinguishes a fresh allocation when a tag is reused; it is not a scalar-value revision. The base has \((p,s)=(0,1)\). Aliasing preserves the certificate; slicing at \(a\) changes \(p\) to \(p+sa\); reversing a nonempty view changes \((p,s)\) to \((p+s(k-1),-s)\). For an empty reverse the implementation leaves \(p\) unchanged and negates \(s\); there are no position equations to satisfy. A clone starts a fresh allocation key and resets \((p,s)\) to \((0,1)\). Snapshots record frozen values and a frozen mode; they are not writable aliases of their sources. Array lengths and cell references remain fixed while scalar values change.

Induction on these rules proves that live local position \(j\) references exactly the base cell at \(f(j)\). Consequently the common restriction between two live views is derived as

\[
\{(j,\ell):r_A=r_B\ \land\ f_A(j)=f_B(\ell)\}.
\tag{7}
\]

This is an actual pullback of native position maps. Neither its pairs nor the maps' final composition are supplied as matching inputs. Reading the construction records and composing their effects produces them. For arbitrary native transformations, the same argument requires their actual specified position maps and write laws; equation (6) is specifically the slice/reversal family.

### 5.3 Fresh concrete assembly

Start with a four-cell zero array \(r\). Independently export

\[
A=\operatorname{Reverse}(\operatorname{Slice}(r,0,3)),\qquad
B=\operatorname{Slice}(r,1,3).
\]

The derived position sequences are \((2,1,0)\) and \((1,2,3)\). Equation (7) gives exactly

\[
\{(0,1),(1,0)\}.
\]

After the actual native command \(A[0]:=7\), the reader returns \(B=(0,7,0)\). A mutable clone of the initial \(B\) remains \((0,0,0)\), as does a frozen snapshot. Re-reading the original live \(B\) follows its existing cell references; it does not recreate the initial snapshot.

Base tags alone are insufficient: on one zero base, single-position views selecting positions zero and one have the same displayed value and the same base tag. Writing through a second view selecting position zero changes one of those views and not the other. A source interface hiding the parent/coordinate records makes these histories observationally indistinguishable to the separate authors. Restoring access to the actual slice parameter before export repairs this particular failure.

The executable `restrictions.py` checks certificates against a separate oracle implemented by lists of mutable cell references. It also runs a fresh reader with only exported certificates, values and the acknowledged write. These certificates are a sufficient normal form, not a claim of minimum storage for every workload. For example, a fixed single snapshot sum may need no origin tag or coordinate information at all.

## 6. An edit-sensitive identification with an optimal authoring procedure

### 6.1 Native production and isolated promises

One native session allocates three distinct atom records, with fixed public port roles \(A,B,C\), initially valued zero. There are three public possible wire slots \(AB,AC,BC\). Production optionally executes `Wire` at each slot. This generates eight initial graphs from operations. The program does not take a partition of \(\{A,B,C\}\) as input.

At any moment define

\[
u\sim_E v \quad\Longleftrightarrow\quad
\text{there is a path from }u\text{ to }v\text{ using the current wires }E.
\tag{8}
\]

A projected switch at port \(u\) denotes its current equivalence class \([u]_E\). The atom records remain distinct. Equality of projected native switches means equality of these classes, not identity of atom records and not equality of port labels.

The joint native operations are:

- `Cut(e)`: remove wire slot \(e\), if present, and preserve all atom values. Removing an absent wire also succeeds.
- `Set(u,b)`: set the value at every atom in \([u]_E\) to \(b\).
- A demanded answer at \(u\): return its current native value.

Cutting can split an equivalence class. The class value is well-defined throughout: initially all values are zero; after a cut every new class is a subset of an old class; a Set changes one entire current class to a constant and preserves every other class. Wire insertion occurs only during zero-valued production; the post-export edit language is Cut/Set.

Each isolated drawing promises the initial scalar readings and sums of its displayed ports, with multiplicity. It does not promise an independent cross-port live write/read experiment. Author L displays \(A=0\); author R displays \(B=0,C=0\). These isolated promises are fulfilled in every initial graph.

### 6.2 Who can acquire and retain what

| Phase/participant | Available operations and observations | Retained result |
|---|---|---|
| Production service | Allocate atoms; optionally wire each of the three slots | Actual native graph and values |
| L before export | Initial A value; inspect actual AB and AC slots | Two wire bits, initial drawing, fixed-role edit routes |
| R before export | Initial B and C values; inspect actual BC slot | One wire bit, initial drawing, fixed-role edit routes |
| Authors together | No pre-export communication in the independent-author theorem | No centrally computed answer is available |
| Reader after assembly | Read drawings and marks; invoke retained Cut/Set routes | One global belief and the acknowledged edit sequence |
| Native service after export | Execute Cut/Set, returning the same success acknowledgment in every state | No Read, Inspect, comparison or topology reply is available |

Routes are opaque capabilities bound to the fixed public roles in this one session. They do not expose the graph. The service retains the actual native state so that edits are actual mutations. This retained service and its bindings are part of the native recovery cost, not free provenance marks. Artifacts are trusted exports of these author procedures; cryptographic authenticity against malicious authors is outside this model.

### 6.3 The consequential edit

Compare the production results

\[
E_P=\{AB,BC\},\qquad E_T=\{AB,AC,BC\}.
\]

Both yield the same displayed zeros and the same initial quotient: all three projected switches are equal. Atom identifiers and even the complete initial equality partition agree.

Now execute `Cut(AB); Set(A,1)`.

| Initial native history | Native values afterwards | Required answer at B |
|---|---|---:|
| Path \(E_P\) | \((1,0,0)\) | 0 |
| Triangle \(E_T\) | \((1,1,1)\) | 1 |

Thus an initial identity partition cannot replace the required evidence for this edit language. The wire topology determines how identity changes. This example concerns a quotient generated by paths and changed by deletion, not equality of source labels.

If the AC inspection is denied and its mark omitted, both authors' complete permitted observations are the same in these two histories: AB and BC are present; all visible values are zero; the roles and capabilities agree. Every later Cut/Set acknowledgment also agrees. No permitted later question distinguishes them. Enabling the actual AC-slot inspection before export and retaining its Boolean reply restores this work. This is an inspection of a native link slot, not a newly named overlap oracle.

### 6.4 Three bits are sufficient and necessary for all scripts

**Theorem 3.** Under §6.2, arbitrary finite Cut/Set scripts and native value demands require and admit exactly two fixed-width provenance bits from L and one from R.

**Sufficiency.** L records the inspected AB and AC bits; R records BC. The reader derives the current equivalence classes by path reachability. It sends every demanded edit through its native route and updates the retained graph and values with the same rule after success. Initially both native and retained states agree. Cut removes the same edge from each, and Set computes the same reachable class from each. Induction on script length proves equality of every subsequently returned value. This establishes every finite script, not merely the finite tests.

**Necessity.** Any two distinct initial graphs differ at an edge \(e=uv\). Cut the other two slots, set \(u\) to one, and demand the value at \(v\). The answer is exactly the presence bit of \(e\). Hence all eight initial graphs have different promised future behavior. Fixing R's input while varying L's four possible AB/AC inputs forces four distinct L messages; fixing L's input and varying BC forces two distinct R messages. The lower bounds are two bits and one bit respectively, attained above. ∎

If the only allowed source inspections read one wire bit each, all three must also be inspected for the all-script guarantee. Skipping a slot leaves two histories differing only at that slot and having identical inspection transcripts. The distinguishing script just given refutes the skipped inspection.

The software independently derives this behavior partition from native transition closure, and enumerates all author encoding partitions. It finds the same optimum without receiving a task-equivalence table.

### 6.5 The question and the marks change with the promised work

Restrict the task to exactly `Cut(AB); Set(A,1); demand B`. Write the initial AB, AC and BC bits as \(x,y,z\). Executing the native laws gives

\[
\text{required answer}=y\land z.
\tag{9}
\]

AB is irrelevant because it is cut. L therefore needs only AC; R needs BC. Both binary distinctions are necessary for independent fixed-width exports: fix the other bit to one. The optimum is one bit from each author.

If one authorized inspector can access both slots **before export and after the exact task has been fixed**, the generated question is: inspect AC; if absent, answer zero; otherwise inspect BC. It uses one or two native inspections and publishes one answer bit. Both answers occur, so one published bit is necessary. It is a different information architecture from the independent-author case. Establishing shared access or transmitting an inspection reply to that inspector has its own coordination cost.

The synthesizer constructs this question by testing native task outcomes against each permitted slot inspection. Its input is not equation (9), the pair of relevant slots, or a preselected conjunction query. Equation (9) is separately checked against the native execution in all eight cases.

Other changed promises give different evidence requirements while the isolated zero drawings remain unchanged:

- **Only snapshots:** retain no wire bits; all initial scalar demands and snapshot sums are determined.
- **A live Read route at assembly:** retain no wire bits, execute each required native edit, then pay for the native read at each demanded port. The original no-read theorem no longer applies.
- **Production forbids Wire(AC):** only four initial graphs are generated. For the same arbitrary Cut/Set workload, AB from L and BC from R suffice, and each is necessary. The full-work optimum falls from three bits to two because AC is now a public constant.
- **Connected production and no future cuts:** every port always belongs to one current class. The reader tracks its single value; no topology bits are needed. Connectedness can be guaranteed by production, for example by creating a spanning path before optional extra wires. Restoring Cut distinguishes the different connected graphs again.

### 6.6 Fresh assembly, including a third port

The fresh export has L's marks `AB=true, AC=true`, R's mark `BC=true`, the three initial zeros, and the declared edit routes. The reader process receives only those two artifacts, the public native-law module and this work script. It receives no private native graph file or production trace.

| Step | Requested native operation or demanded value | Returned value |
|---:|---|---:|
| 1 | Demand B | 0 |
| 2 | Cut AB | — |
| 3 | Set A to 1 | — |
| 4 | Demand B | 1 |
| 5 | Demand C | 1 |
| 6 | Cut AC | — |
| 7 | Set A to 0 | — |
| 8 | Demand C | 1 |
| 9 | Demand A | 0 |
| 10 | Set C to 0 | — |
| 11 | Demand B | 0 |

The process emits an executable plan. The separate native runner executes its five edit requests in order and releases each subsequent predicted answer only after the preceding edits succeed. The native values agree with all six answers. This is sound because the service is deterministic, the edit operations are total on these states, and no external edits occur. It is not a claim that precomputed answers remain current under unreported concurrent edits.

`Q176-drawings.svg` displays exactly the source-dependent marks present in the two typed JSON exports, together with a state derived from them. The executable reader consumes the JSON records. No OCR capability or perceptual reading-cost bound is assumed.

Partial joins keep complete alternatives. In the path example L's marks alone leave both possible BC choices; the snapshot answer zero is already safe. After edits, a late initial R record filters the retained initial choice and its evolved state together. This is delayed delivery of a pre-edit inspection, not a fresh inspection of the edited graph. A fresh revisit would require a state-at-inspection or edit-position predicate. A contradictory later initial record is rejected. A separate test rejects the three jointly inconsistent identity assertions from §3.

## 7. Accounting

The semantic three-bit bound is deliberately narrower than a complete deployment footprint.

| Charged resource | All-script graph construction |
|---|---|
| Native evidence acquisition | L reads two link slots; R reads one. Each is a paid native observation. |
| Public provenance payload | Two bits from L, one from R. Initial zeros and public role bindings are fixed across the eight histories. |
| Coordination | No author-to-author messages. Publication transmits three evidence bits plus framing and capability material. A joint-inspector variant must price the access or communication creating that joint observer. |
| Reading the marks | Three binary mark reads in the abstract medium; the JSON implementation reads its complete serialized files. |
| Reader semantic retention after full assembly | Three initial-wire bits, three current-wire bits and three current-value bits in the implemented late-evidence design. The original three evidence bits serve as the initial-wire bits; they are not an extra fourth copy. |
| Partial-join retention | The reference reader explicitly stores all remaining alternatives, each retaining initial and current state. This is larger than a compact constraint formula. No minimum-memory claim is made for it. |
| Native retained state | Three current-wire bits and three current-value bits, plus live route bindings. This is required to mutate the actual native source. |
| Native recovery | One native operation per demanded Cut or Set. No native read in the evidence-based construction. Reader path traversal and value updates are also paid computation. |
| Public description | Operation semantics, roles, encoder/decoder programs and any decision tables. These are not runtime evidence and are not free when comparing total system sizes. |
| Concrete files | JSON keys, string values, formatting, Python records and SVG labels have byte costs beyond the abstract binary payload. The replay writes exact input-file byte sizes to its results. |

If no later initial evidence can arrive, the reader may discard the initial mask after assembly and retain only the current graph and values. That is a different retention promise. The delivered reader preserves initial choices to support the late joins requested here.

For \(m\)-handle equality, add both handle observations, both encoded marks, their decoding, and route retention to the bill. For array restrictions, add the inspections of each construction step, the base-tag read, map composition, certificate storage, retained values where required, and the native write/read routes. A clone or snapshot may also need its own values; a provenance label cannot supply them.

For a concrete sufficient array-certificate budget, suppose there are \(M\) possible allocation keys and every base has length at most \(N\). A fixed-width key, start, stride, length and mode use at most

\[
\lceil\log_2 M\rceil+\lceil\log_2(N+2)\rceil+1+
\lceil\log_2(N+1)\rceil+1
\]

bits. The start range \(-1,\ldots,N\) covers empty reversed/restricted views. Values of width \(w\) add \(kw\) bits for a view of length \(k\), when those values must be retained. Reading a construction path of length \(d\) costs \(d\) record accesses if one native access returns the complete constructor record; a field-level interface must charge its individual field reads instead. This is a sufficient encoding and acquisition bound, not an optimality theorem for all array tasks.

There is no claim that retaining every identifier is always expensive relative to the optimum. In the \(m\)-handle equality control it attains the optimum. In the three-wire generator, a minimal canonical log of its three independent choices also takes three bits. The construction saves the designer the decision of which distinctions and inspections are necessary; it does not claim an information saving over a baseline already retaining precisely those distinctions. If production additionally permits repeated idempotent Wire operations, their ordering and multiplicity can be discarded because the proved native update behavior depends only on the resulting edge set.

## 8. Comparison on the same work

| Baseline | What it already solves | Result on the examples and remaining design decision |
|---|---|---|
| Full histories and identifiers | Retain every legally observed construction step, identifier, revision and route. | Complete accessible observations are maximal legal evidence. They suffice exactly when their classes pass the criterion. Unavailable global history is not an admissible baseline. IDs attain switch equality, but alone omit array position maps and graph wires. |
| Possible-world joins | Conjoin evidence over jointly interpreted alternatives and answer only what all alternatives support. | This is exactly the semantic assembly used here. The additional task is to derive the alternatives from operations and synthesize the observations/marks before access expires. There is no new join semantics. |
| Agreement of marginal observations | Check consistency of local values or pair projections. | All-zero snapshots pass but do not settle live cross-edits. The equality and parity examples show why joint constraints cannot be reconstructed from arbitrary pair projections. |
| Matching under a supplied interpretation law | Search maps satisfying the supplied preservation law and anchors. | Once the array maps or graph semantics are supplied as a finished interpretation problem, this already applies. Here their relation to actual author inspections and their edit effects is derived from production. |
| Gluing along a supplied overlap | Form the prescribed identifications and check compatibility. | Equation (7) supplies an overlap derived from native restriction maps. Without those maps, gluing does not select the correct overlap. After graph cuts, the old quotient is no longer the right identification. |
| Distributed exact function computation | Encode private inputs so a recipient can compute a specified exact joint output. | This exactly describes the static message problem after deriving the native observations and task function. Equation (5) is its equality case; equation (9) is its conjunction case. |
| Distributed observation and recovery synthesis | Choose local programs subject to information flow, native actions and task correctness. | The general criterion is a specialization of this baseline. The finite compiler and the native constructions make the choices inspectable; they are not a new universal synthesis theorem. |

The origin-correlation issue in possible-world joins is established: Imieliński and Lipski explicitly discuss information lost by treating two queries derived from the same original table as independent. Their conditional-table approach supplies a relevant semantic baseline. [IL84] Global consistency versus local projection consistency also has an established relational formulation. [A13]

The synthesis comparison is substantive. Architecture plus temporal specification already defines distributed synthesis, and fixed implementation bounds already give bounded synthesis methods. [FS05, FS13] The contribution here is the explicit native-to-observation compilation, its scheduling/capability constraints, and the checked exact application; it is not a claim that searching local strategies is new.

The three linked project results have the following precise roles:

- **Q135:** takes a public compatibility relation \(R\) and derives marks and witness-search costs. Here the work preceding that interface is made explicit: derive task-relevant relations and the permitted evidence for them from native operations.
- **Q158:** derives dictionaries under supplied interpretation laws and uses supplied legal observations. Its scope already states that a planner cannot invent a cross-source channel. Here the question is compiled from earlier native inspections and can fail when their access window closes.
- **Q118:** transports one retained witness through an entire edit script. The same obligation is respected by (3) and by retaining initial/current native alternatives. The report adds the acquisition and independent-author encoding decision that precedes that transport.

These descriptions refer to the linked files at commit `1595e0a`; see the source list. No stronger novelty claim is needed to resolve Q176.

## 9. What a failure report must provide

For a finite instance, return the actual incompatible histories or the finite losing strategy certificate, together with the access budget being refuted. A collision of one candidate code refutes that code, not every code. Exhausting all bounded controller choices proves failure only within those declared bounds. Failure even under complete legal observations is an information failure and survives arbitrary increases in mark length.

For the concrete no-AC graph variant the failure report is fully explicit:

- Histories: Wire AB then BC; versus Wire AB, AC then BC.
- Complete observations: identical zeros, identical AB/BC replies, identical fixed roles and capabilities; no AC inspection is permitted.
- Later observable replies: all requested edits return the same success acknowledgment.
- Required work: Cut AB, Set A to one, return B.
- Incompatible native answers: zero versus one.
- Attainable repair: permit the raw AC-slot read before export and retain its reply, or add a paid live read of B after the edit.

Changing the wording of a question after these originals become inaccessible does nothing: the permitted native channel still has no distinguishing reply. The report therefore locates both the missing evidence and the phase in which it can be obtained.

## 10. Why the unrestricted problem has no total effective solver

**Theorem 4.** No algorithm decides exact authoring-and-joining feasibility for every computable native production/access description.

**Proof.** Given a program \(M\), define a native service as follows. Initially allocate two distinct zero switches at ports A and B. The service may perform any finite number of hidden simulation steps of \(M\) before export. On detecting that \(M\) halts, redirect B to A's switch. Export is allowed before any simulation step and after any finite number; export freezes this production phase. Every visible value remains zero.

Authors can observe only their local zero values. They cannot observe the clock, simulation steps, allocation names or reference equality. They cannot communicate any extra information about those hidden choices. After export, the reader can Set A to one, receives a fixed acknowledgment, cannot read B, and must return B's live value.

If \(M\) never halts, B remains distinct in every history; performing the write and answering zero is correct. If \(M\) halts, one export before its simulation and one export after halting have the same complete accessible evidence but require zero and one. No authorized protocol is correct for both. Thus a protocol exists exactly when \(M\) does not halt. A total feasibility solver would decide non-halting and hence halting, which is impossible. ∎

For completeness, undecidability of halting follows by diagonalization: a supposed decider for whether program \(p\) halts on input \(p\) would allow a program that loops precisely when the decider predicts that it halts. Applying the prediction to that program contradicts either answer. Turing's original computability paper is the primary historical source. [T37]

This construction has only two displayed switches and a terminating requested edit/answer task. The unbounded state lies in hidden native production. A finite description is therefore not enough for Theorem 2: finite state/action bounds, an effective task abstraction proved sufficient, or another decidable restriction is needed. Adding the pre-export reference comparison or the post-write native read gives the concrete repairs already analyzed in §4.

## 11. Executable evidence and request closure

The bundle includes native laws, authoring, an independent reader, exact encoder and inspection searches, a native replay, and independent audits. Run from the extracted directory:

```sh
python3 q176_check.py
python3 q176_audit.py
python3 restrictions.py
python3 q176_controls.py
python3 q176_reader.py left.json right.json fresh-work.json
```

The first command regenerates the graph artifacts and native replay. The reader command alone uses the two declared exports and the public work script. It emits native requests and answers; it does not perform a hidden source read. The check command executes the requests against the separately retained native source and verifies the answers.

The graph check establishes:

| Check | Result |
|---|---:|
| Initial graphs generated by optional native Wire operations | 8 |
| Reachable native states under Cut/Set | 28 |
| Stable behavior classes of those states | 28 |
| Distinct initial future behaviors | 8 |
| Initial current-equality partitions | 5 |
| Initial-history pairs with generated distinguishing scripts | 28 |
| Independent-author partition pairs searched | 30 |
| Feasible full-work partition pairs | 1 |
| Minimum full-work provenance bits | L: 2; R: 1 |
| Minimum fixed-work provenance bits | L: 1; R: 1 |
| Native/reader reachable pairs checked | 126 |
| Native/reader edit transitions checked | 1,134 |
| Independently checked native transitions | 252 |
| Independently distinguished pairs of native states | 378 |
| Fresh native edits / demanded answers / native reads | 5 / 6 / 0 |

The independent graph audit uses a disjoint-set calculation to derive classes, rather than the implementation's path traversal. It checks all native transitions and constructs an edge-isolating distinction for each pair of distinct states. These finite checks supplement, rather than replace, the induction and lower-bound proofs.

The restriction checker examines 7,770 unary production programs of depth at most three with initial lengths zero through five, 8,490 native position-reference identities, and 21,444 pairs of views. It checks allocation generations, mutation denial for snapshots, cloning after an edit, and three missing-field failures. The controls checker separately exhausts all encoder partitions for equality on common handle sets of sizes one through five, checks the witness/parity obstructions, and verifies both changed-production cases. Exact outputs are saved in the accompanying JSON result files.

The report resolves the request's individual obligations as follows.

| Requested issue | Resolution |
|---|---|
| Derive joint interpretations from native production | Reachability and operational task semantics, §§1–2; executable graph generation and array normalization. |
| Establish who can obtain missing evidence and when | Explicit phase/access contracts, §§4–6; synthesized slot-inspection question. |
| Equal labels versus origin semantics | Injectivity control, derived common restriction, and changing native quotient. |
| Harmless unresolved overlap | Acceptance intersection and winning-belief criteria; zero-bit snapshot examples. |
| Native work after a change | Retained capabilities, actual native mutations, invariant and fresh replay. |
| Impossible evidence and attainable repair | Two-history switch and path/triangle failures, with raw comparison/read/inspection repairs. |
| Third drawing and subsequent compositions | One global history constraint and initial/current coupling; contradictory and late-join checks. |
| Same drawings under changed laws/access | Snapshot, no-AC, live-Read and connected/no-Cut variants. |
| Complete general applicability claim | Exact bounded synthesis; explicit undecidability beyond unrestricted computable descriptions. |
| Baselines and resource costs | §§7–8; the procedure is correctly identified as operational synthesis with possible-world semantics. |

## Sources

- **Q135:** [Witnesses for independently loaded views with a given compatibility relation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q135.md).
- **Q158:** [Correlated interpretations under given laws and anchors](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q158.md).
- **Q118:** [Transporting a retained witness through changes](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q118.md).
- **IL84:** Tomasz Imieliński and Witold Lipski Jr., *Incomplete Information in Relational Databases*, JACM 31(4), 761–791 (1984). [Paper](https://www.inf.unibz.it/~nutt/Teaching/FDBs1718/FDBsPapers/imielinskiLipski-JACM-84.pdf).
- **A13:** Samson Abramsky, *Relational Databases and Bell's Theorem* (2013). [Paper](https://arxiv.org/abs/1208.6416).
- **FOZ:** Orr Fischer, Rotem Oshman and Uri Zwick, *Public vs. Private Randomness in Simultaneous Multi-Party Communication Complexity*. [Paper](https://www.cs.tau.ac.il/~roshman/papers/FOZ16.pdf).
- **FS05:** Bernd Finkbeiner and Sven Schewe, *Uniform Distributed Synthesis*, LICS (2005). [Authors' publication page](https://finkbeiner.groups.cispa.de/publications/2005-uniform-distributed-synthesis/).
- **FS13:** Bernd Finkbeiner and Sven Schewe, *Bounded Synthesis*, STTT 15, 519–539 (2013). [Authors' publication page](https://rct.cit.tum.de/publications/2013-bounded-synthesis/).
- **T37:** A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, Proceedings of the London Mathematical Society s2-42, 230–265 (1937; received 1936). [Paper](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf).
