# Q163 · Staged records and inspections derived from native laws

**Resolution of Q163-request-02.** The result is an exact construction for two independently specified native classes, a composition theorem, and an order synthesizer. The first class loses a relation that certifies which destructive continuation preserves the requested value. The second consumes the arguments of a Boolean task before a destructive continuation becomes available. Neither input supplies a sufficient record, a game state, a winning update, or a stage decoder.

The constructions jointly derive what a mark means, how it can be written while a reading is available, and which later action it licenses. Their lower bounds quantify over every controller admitted by the stated medium and native laws. The complete implementations, generated certificates, counterexamples, diagrams and verification runner accompany this report.

## 1. Results and their exact scope

| Native input | Derived result | Scope of optimum |
|---|---|---|
| Mode-dependent Boolean panel values and task; full transient mode flash before choice | Cover by valid panel/decoder continuations | Exact minimum marker states; exact worst opening-plus-decoding cost at a stated capacity |
| A marked set of size \(r\) among \(m\) ports, each marked child forced to denote the original value | \(m-r+1\) marker states; a streamed capture rule; a certified destructive entry | Exact peak decision memory, including arbitrary nonlinear controllers |
| Boolean task \(F\), independent consumed input bits, fixed read order, end-only panel access | Residual functions, their native meanings, update transfers and final panel choice | Exact marker states under the declared programmable-marker primitive |
| Conjunction of equalities on disjoint variable pairs | \(W_t=2^{u_t}+\mathbf1[c_t>0]\); actual binary-register instructions | Exact states and binary capacity for the stated register operations |
| Equality task and native precedence constraints on a conveyor loaded before observations | A legal order minimizing the peak \(W_t\) | Exact over all permitted preloaded orders |
| A finite homogeneous sequence of replica and stream constructors | Reusable record, conditional entries, final Leaf readback | Exact peak marker states: maximum of the local requirements |

Here \(u_t\) counts equality pairs with exactly one endpoint consumed, and \(c_t\) counts pairs with both endpoints consumed.

The raw-source recognizers and certificate checkers are in [branch_method.py](branch_method.py), [stream_method.py](stream_method.py), [order_method.py](order_method.py), and [mixed_subject.py](mixed_subject.py). The statements below include proofs; [verify_all.py](verify_all.py) independently exercises the generated instructions and separating witnesses.

### What is actually native

A designer supplies:

1. An initial-state grammar or Boolean circuit, including all admissibility constraints.
2. The requested fact of the **initial** state.
3. Which action reads which value, what that action deletes, and when later actions become legal.
4. Which operands a capture transfer may use while a reading is visible.
5. The surviving record medium, its capacity and primitive costs.
6. The public phase information and the exact fresh-reader handoff.

A capture program is installed before any source-dependent reading. During its declared window it may use the current reading and the existing record. After that window, the reading is unavailable. A returning reader receives only the declared record and public phase.

In the marker medium, a preinstalled finite transfer may place one marker at a permitted position. Thus a table mapping the old position and the current flash to a new position is physically admitted by the model. This is an explicit input capability. The report does not infer that capability merely from a count of abstract states.

The binary-register construction below uses a weaker, explicit instruction set. During one flash it executes at most one CopyFlash or XorFlash instruction, then closes the flash; subsequent Not, And and Clear instructions operate only on stored cells. Its cell allocation and instruction sequence depend on the public phase, not on unrecorded history.

### Every surviving channel

The protocols assume canonical handoff: initial panel exteriors are independent of hidden values; previous site labels, action labels, path marks, variable delays and operator memory do not survive. A chosen child is rebased to the same public next-stage interface. These are native laws, not assertions that an uncharged human observer has forgotten.

A marker with \(M\) positions has \(M\) possible retained states. It needs \(\lceil\log_2 M\rceil\) binary cells if binary encoding and the corresponding updates are available. Its printed \(M\)-position scaffold and installed legend are physical resources too. The supplied drawings show the scaffold. The static program and legends are source-independent installation costs; they are not data memory.

The public position is also declared. A stream of \(n\) compulsory readings has \(n+1\) boundary positions. It may use a fixed mechanical position or a counter of \(\lceil\log_2(n+1)\rceil\) bits. That position cannot convey a previous value when every run follows the same compulsory scan, but its hardware is still charged separately. During a reading, the native flash itself is one transient bit, or a declared larger alphabet. Fixed capture and handoff control states are part of the installed apparatus. The memory bounds concern source-dependent information surviving the specified boundaries, not the total size of the apparatus.

Audit logs, original-state fixtures, source-dependent resource meters and explanatory before/after drawings retain additional information. They are explicitly external verification artifacts. They are not passed to a fresh reader. The interactive inspection gives the reader only the current declared view; its simulation is an information-flow model, not protection against inspecting the implementation's source code.

## 2. The selector diagnostic is completely determined

Let the original state be \((s,u,v)\in\{0,1\}^3\), with independent coordinates, and let

\[
T(s,u,v)=
\begin{cases}
u,&s=0,\\
v,&s=1.
\end{cases}
\]

Opening panel \(a\in\{0,1\}\) returns its bit and deletes the other panel.

### Selector before commitment

The compulsory first operation flashes \(s\). While it is visible, write the mark \(m=s\). Erase the flash. The fresh reader reads \(m\), opens panel \(m\), and returns the opened bit. One retained bit suffices.

No fixed opening succeeds. If panel 0 is fixed, take \(s=1\), keep \(u\) fixed and vary \(v\). The entire lawful observation after that choice is unchanged but the required answer changes. Panel 1 fails symmetrically. This remains true if the fixed-opening policy remembers the selector.

An empty record also fails. After erasure, its fresh reader receives the same public state for \(s=0\) and \(s=1\), so must make the same choice. In particular, consider two originals with the same \((u,v)=(0,1)\) and opposite selectors. Every same opening returns the same result for those originals, while their required answers differ. Thus two decision states are necessary and sufficient.

The mark does **not** encode the final answer: for either mark, the selected payload can still be 0 or 1. It preserves the action distinction. The final answer is acquired later.

### Selector after irreversible commitment

Now choose panel \(a\) before any selector observation. Later the selector may be read and retained without a capacity bound. For that fixed \(a\), set \(s=1-a\), keep the chosen panel bit fixed, and vary only the other bit. The chosen panel reading, the later selector reading and every retained function of those readings agree in the two originals; their required answers differ.

Therefore **no record capacity restores the full guarantee under this order**, even if the entire available observation history is retained. The obstruction ranges over both possible commitments and every subsequent update and decoder. It is a loss of acquisition opportunity.

With the full later selector and opened value \(b\) available, the exact attainable answer set is

\[
A(s,a,b)=
\begin{cases}
\{b\},&s=a,\\
\{0,1\},&s\ne a.
\end{cases}
\]

Reporting this set is sound and maximally informative for that observation. Both values in the second case have explicit compatible originals, so no always-correct singleton refinement exists there.

Moving the selector flash before commitment restores the one-bit protocol. Alternatively, a declared operation that preserves or restores access to the unchosen panel removes the collision: with the later selector still available, read the required panel. That repair pays for the extra access or preservation operation and changes the native law. Adding storage alone does not.

The early, empty-record and delayed certificates are generated from raw Boolean expressions in [branch_examples](branch_examples). They are also shown in [Q163-staged-controls.svg](Q163-staged-controls.svg).

## 3. A principle for joint record and action synthesis

At a public phase \(p\), let \(\Gamma_{p,m}\) be a predicate on pairs \((x_0,x)\) of initial and current native states, saying what may be true when record \(m\) survives. These predicates are proof annotations, not extra runtime data.

For each reachable \((p,m)\), jointly choose:

- one lawful next action;
- a permitted capture instruction or preinstalled transfer for its possible reading;
- the next record labels and their predicates;
- a terminal answer rule when the protocol stops.

A certificate must establish:

1. **Initialization:** every admissible original starts in its entry predicate.
2. **Lawfulness:** the chosen action is legal for every native state admitted by that predicate.
3. **Preservation:** every permitted native result and its implemented update establishes the successor predicate.
4. **Answer:** every terminal predicate forces the returned answer to equal the requested original fact.
5. **Termination:** the native finite stage order, or a decreasing rank on reachable native/controller product states, forces a terminal step.

The selecting reader uses only \(p,m\). The checker may quantify over the initial and current native states to prove its guarantee. It does not give those states to the reader.

Timing belongs in condition 3. If the medium requires an instruction to be selected before the flash, the condition is

\[
\forall m\;\exists I_m\;\forall o:
I_m\text{ is legal and establishes the stated successor}.
\]

It is not a separate instruction chosen after each erased \(o\). A medium allowing automatic guarded instructions during the flash has a different, explicitly stronger law.

For a finite native state system and finite medium, this certificate form is complete for deterministic finite controllers that terminate on every permitted run: use their exact reachable native/controller predicates. A reachable nonterminal cycle would permit a nonterminating run; therefore a finite winning product admits a longest-remaining-path rank. Conversely, the five conditions prove correctness by induction and termination by the rank. This supplies a finite synthesis baseline; it does not make the general search small.

The contribution below is to derive the predicates, transfer rules and continuations from native syntax with structural formulas. The designer does not first supply the sufficient product state.

### The correct continuation quantifier

A record class needs **one continuation that works for every native past assigned to that class**. It need not make every possible continuation work. Its condition is

\[
\exists\text{ chosen continuation }\pi\;\forall\text{ compatible pasts }h:
\pi\text{ succeeds from }h.
\]

Replacing this by preservation of every possible action distinction can require more memory. Replacing it by pairwise existence of a common continuation can require too little. Both mistakes have native counterexamples below.

## 4. Native mode-dependent panels yield a continuation cover

### Input grammar

An original is \((h,x)\), where \(h\) ranges over a finite declared mode alphabet \(H\), and \(x\) assigns independent bits to declared payload variables. The designer supplies raw Boolean expressions:

- \(P_a(h,x)\): the bit stored at panel \(a\);
- \(T(h,x)\): the requested original bit.

Constants, payload variables, mode equality tests, NOT, XOR, AND, OR and conditionals are supported. Exactly one panel opening is required; it returns one bit and destroys alternative access. A full mode flash precedes selection unless the input explicitly requires earlier commitment. The mode flash is one \(|H|\)-valued observation, not necessarily one binary observation.

The marker transfer is preinstalled. Its only source-dependent input during this flash is \(h\). Panel values remain sealed.

### Derivation

For every panel \(a\) and unary Boolean decoder \(d\) in

\[
\{0,\;1,\;\mathrm{id},\;\mathrm{not}\},
\]

derive the set

\[
C_{a,d}=\{h\in H:\forall x,\ d(P_a(h,x))=T(h,x)\}.
\]

The compiler evaluates the raw expressions. For every excluded mode, it emits a payload assignment on which that continuation fails. The sets \(C_{a,d}\) are outputs.

**Theorem 1.** The least number of retained marker states is the least number of these sets whose union is \(H\). If their union is not \(H\), no finite or unlimited record solves the task within this action law.

**Necessity.** After a marker value is fixed, a fresh reader chooses one panel. Any later answer computation, however complicated, induces one of the four functions of its one-bit result. Thus each marker value names a single pair \((a,d)\). Every mode encoded by that marker must belong to \(C_{a,d}\). The chosen sets cover every admissible mode.

**Sufficiency.** Choose a cover, label its entries by marker positions, and assign each mode to an entry that covers it. Install that mode-to-marker transfer. After erasure, the marker selects its panel and decoder. The defining universal equality proves correctness for every payload assignment.

An optimum need not be unique. A selected cover and its mode-to-marker assignment define the actual partition of modes. Pairwise compatibility does not define a canonical equivalence relation that can replace this choice.

The theorem concerns universal deterministic guarantees. Randomization cannot improve a guarantee required for every permitted random outcome: fix the random choices to obtain a deterministic controller.

### Exact costs and partial guarantees

With column cost \(c_{a,d}=c_{\mathrm{open}}(a)+c_{\mathrm{decode}}(d)\), the least worst-case such cost under capacity \(K\) is the first threshold at which the affordable columns admit a cover of size at most \(K\). The cover certificate checks

\[
D(\varnothing)=0,\qquad
D(S)=1+\min_{C:S\cap C\ne\varnothing}D(S\setminus C).
\]

Every argument shrinks strictly. Infinity denotes an uncovered set. The checker verifies the native columns, recurrence values, selected codebook, threshold and previous infeasible threshold.

Acquisition, marker initialization/write, marker read and answer readback are separately charged. This is an exact optimum for the stated opening-plus-decoding objective, not a claim that all resource counts are simultaneously minimal.

If a specific implemented controller reaches record \(m\), opens \(a\), and sees \(b\), the exact partial answer is

\[
A(m,a,b)=
\{T(h,x):g(h)=m,\ P_a(h,x)=b\}.
\]

An empty set means that result is not reachable. A singleton certifies its value; \(\{0,1\}\) certifies only the remaining ambiguity. Different unsuccessful action choices can produce incomparable partial information, so there is no asserted universal “best partial policy” without a further objective.

### Delayed commitment criterion

If panel \(a\) is irrevocably chosen before the mode flash, all record positions must use that same \(a\), although the later mode may select different decoders. Unlimited capacity succeeds exactly when some panel satisfies

\[
\forall h\in H\;\exists d:\ h\in C_{a,d}.
\]

For a failed panel, the compiler gives a mode and two payload assignments with the same panel bit but different targets. Such a collision defeats every later record and decoder. This is the exact earlier-commitment obstruction used in the diagnostic.

### Action memory and answer memory differ

Take independent bits \(s,x\), task \(x\), a direct panel \(P_D=x\) of opening cost 2, and a masked panel \(P_M=x\oplus s\) of cost 1. The delivered fixture charges each unary decoding operation cost 1.

One record state suffices: always open the direct panel. The modes may be merged because that chosen continuation works for both. If the cheaper masked panel is chosen, retain one selector bit to choose identity or NOT after reading it. Here both records select the **same panel**; their distinction enables final answer decoding.

The diagnostic has the reverse dependency: its records select different panels with the same identity decoder. Thus “remember the final answer” and “remember enough to acquire the answer” are distinct design problems.

Requiring the direct-panel policy's record also to support the masked panel would incorrectly demand an extra bit. The generated opening-plus-decoding cost comparison gives one state/cost 3 and two states/cost 2. Acquisition and marker operations remain separately charged.

### Pairwise compatibility is insufficient

There are three ports \(A,B,C\), a target bit \(z\), and a mode naming one unmarked port. The other two are marked and forced to store \(z\). The unmarked value is unrestricted, including accidental equality with \(z\).

The universally valid actions are:

| Unmarked port | Valid entries |
|---|---|
| \(A\) | \(B,C\) |
| \(B\) | \(A,C\) |
| \(C\) | \(A,B\) |

Every pair of modes has a common valid entry. All three have none. Therefore the graph that adds an edge only when two pasts have no common winning continuation has no edges, yet a one-state record fails. Two continuation columns cover the modes and one bit suffices.

This is a three-way cover obstruction. It does not contradict a valid fixed-release conflict graph: the release action here must itself be chosen.

## 5. Growing replica subjects: derive an online mark without enumerating modes

### Native laws, stated without an iff ambiguity

At a replica stage there are \(m\ge1\) sealed child records and a designated set \(S\) of marked ports, with \(1\le r\le m\). The input law is

\[
|S|=r,\qquad
j\in S\ \Longrightarrow\ D(\text{child}_j)=z,
\]

where \(z\) is the original parent denotation. There is **no converse**. Unmarked child denotations are unrestricted and may accidentally equal \(z\). All \(r\)-subsets and all permitted unmarked values are admissible.

This distinction is essential. If the law instead said that exactly \(r\) binary values equal \(z\), every other value would be \(1-z\); NOT decoding could then exploit unmarked ports. That is a different native class.

The membership flags of \(S\) flash one at a time in compulsory port order. Each disappears. Then a fresh reader chooses a port. Entry deletes siblings and membership information, rebases the chosen still-sealed child, and returns no payload. Only the terminal Leaf operation reveals a value.

### Structural derivation and optimum

A marked port preserves the denotation by the native implication. An unmarked port is not universally safe: fix its entire child record and change \(z\) together with the erased marked children. Every subsequent observation along that chosen child agrees while the requested original bit changes.

Consequently, the set of possible selected actions must meet every \(r\)-subset. Its exact minimum size is

\[
\tau=m-r+1.
\]

If fewer than \(\tau\) ports can be selected, their complement has at least \(r\) ports; choose a support from that complement. Conversely, a set \(J\) of \(\tau\) ports has complement of size \(r-1\), so every \(r\)-support meets it.

This proves the lower bound for every allowed controller, not just a particular encoding. The finite raw-expression compiler independently obtains the same answer on small parameters.

### Capture with \(\tau\) states

Choose \(J=\{0,\ldots,\tau-1\}\). Initialize the marker to 0. For every compulsory flag at port \(j\):

\[
m'=
\begin{cases}
j,&m=0,\ 1\le j<\tau,\ \text{flag}=1,\\
m,&\text{otherwise}.
\end{cases}
\]

There is at most one data-dependent marker change. If the final mark is nonzero, that port was observed marked. If it remains zero, no other member of \(J\) was marked; since \(J\) meets \(S\), port 0 is marked. There is no extra “found” bit.

All \(m\) readings still take place. Stopping the scan early would introduce a different timing/access law. The source-independent public scan index supplies \(j\); it is separately costed.

The mark's native meaning is a proved statement about a vanished relation: its named child's denotation equals the parent task value. It need not reproduce the support. The fresh instruction is simply to enter that named port.

For a finite homogeneous replica corridor, this construction composes and reuses the marker. The exact peak is \(\max_i(m_i-r_i+1)\). Section 8 proves the more general mixed composition.

The compiler accepts just the integer native parameters and emits its chosen-port list, instructions and cardinality certificate. It does not enumerate \(\binom mr\) supports. Output size is \(O(\tau)\) when the explicit list is emitted. The million-port case with \(r=999999\) derives two states directly.

### Timing repair and costs

If all membership information arrives only after irreversible entry, some fixed port must belong to every support. For all \(r\)-subsets this happens exactly when \(r=m\). Otherwise the identical-selected-child argument defeats unlimited later memory. Restoring the early flag scan restores the \(\tau\)-state protocol.

For depth \(d\), the provided implementation uses \(\sum_i m_i\) binary acquisitions, \(d\) initializations, at most one additional marker change per nontrivial level, \(d\) marker-directed entries and one Leaf read. These are attained counts, with exact peak memory. Their sum is not claimed to be a joint minimum under an unspecified cost function.

If the Leaf display must also disappear before a final fresh answer reader arrives, capture its bit while visible and include two final-answer states in the peak maximum. The optional final-answer-record mode implements and checks this additional handoff, with its write, clear and read separately reported.

## 6. Consumed streams: the live record must realize the task incrementally

### Independent native source class

A source assigns independent bits to variables \(w_1,\ldots,w_n\). A raw Boolean formula or acyclic gate list defines \(F(w)\). A native conveyor flashes each bit once in its declared order and consumes that cell. A fresh reader at a boundary sees only the public position and record. The payload gate remains locked until every compulsory reading finishes.

The gate then permits exactly one of two openings, with independent payload bits \(u,v\). Opening one returns its bit and destroys the other. The requested original fact is \(u\) if \(F(w)=0\), and \(v\) if \(F(w)=1\).

The input supplies the formula, not an automaton computing it. The native evaluator computes its denotation independently of the synthesized record. At runtime the controller has no complete assignment or transcript.

### Exact residual theorem

At cut \(t\), a consumed prefix \(p\) defines the residual function

\[
R_p(z)=F(p,z)
\]

on the unread suffix in the native order. Let

\[
W_t=\bigl|\{R_p:p\in\{0,1\}^t\}\bigr|.
\]

**Theorem 2.** In the programmable-marker medium, the exact minimum persistent capacity is

\[
M_{\min}=\max_{0\le t\le n}W_t.
\]

**Lower bound.** If two distinct residuals receive the same mark at the same public cut, choose one common suffix \(z\) on which they differ. Give both originals identical payloads \((u,v)=(0,1)\). From that boundary onward, the controller receives the same suffix, applies the same updates, chooses the same panel and receives the same opened bit. Yet the required original answers are different. This defeats every update scheme and answer decoder whose surviving information has fewer than \(W_t\) states.

**Construction.** Label the distinct residual functions at each cut. The initial mark denotes \(F\). On the next flash \(b\), take the appropriate cofactor of the current residual and write the label of that residual at the next cut. At EOF the residual is a constant; choose the panel equal to that constant. This transfer uses only the old record, current flash and public cut, so it is implementable under the stated marker primitive.

The theorem derives record meanings and updates simultaneously. The code's generic fallback constructs residual truth tables from the raw circuit and checks every cofactor transition. Its default explicit limit is 12 variables. This is an exponential fallback, not a scalable claim for arbitrary Boolean syntax.

### Frozen encoding is weaker than online computation

If an external observer retains the complete input until EOF, the one-bit statistic \(F(w)\) chooses the panel. That is a sufficient **frozen decision record**. It does not show that a one-bit live medium can compute that statistic while earlier input bits disappear.

For equality of two \(m\)-bit words presented in blocks, there are \(2^m\) distinct residuals after the first word. Thus the live record needs \(m\) bits, although its final frozen decision has one bit. A full-history observer paid for the unavailable first word somewhere.

This example applies the two-color observation to the route statistic \(F\). It does not apply a fixed-release conflict graph directly to the payload task: if a wrong panel is prescribed, even complete \(w\) and that panel's bit do not determine the desired independent payload.

### Structural equality reduction

Suppose the raw circuit is a conjunction of equalities between disjoint variable pairs. The recognizer accepts conjunction reassociation and permutation, duplicate conjuncts, copy gates, equality written as NOT-XOR, and irrelevant source variables. It derives the pairs from the task syntax.

At cut \(t\):

- If a consumed complete pair disagrees, the residual is constant false.
- Otherwise every pair with one consumed endpoint supplies one required value for its unread mate.
- An unread pair still requires equality of its two unread variables.

There are \(2^{u_t}\) assignments of the pending required values. Each is realizable by a matching consumed prefix. If \(c_t>0\), a mismatching completed pair also makes the constant-false residual realizable.

Distinct pending assignments have distinct residuals: select a suffix that supplies all pending mates for one assignment and makes every unread pair equal. It satisfies that residual and fails any assignment differing at a pending pair. The same satisfying suffix distinguishes each nonfalse residual from the rejecting residual.

Therefore

\[
\boxed{W_t=2^{u_t}+\mathbf1[c_t>0].}
\]

No complete source enumeration is needed to derive these widths or separating suffixes.

For \(m\ge1\):

| Native order and access | Exact peak states | Persistent binary cells |
|---|---:|---:|
| \(a_1,\ldots,a_m,b_1,\ldots,b_m\); end-only gate | \(2^m\) | \(m\) |
| \(a_1,b_1,\ldots,a_m,b_m\); end-only gate; \(m\ge2\) | \(3\) | \(2\) |
| One equality pair | \(2\) | \(1\) |
| Frozen final route, nonconstant equality | \(2\) | \(1\) |

For the grouped order, before any comparison the peak is \(2^m\). After the first comparison the widths are at most \(2^{m-1}+1\le2^m\). For the alternating order, after the first pair a rejecting residual exists; at the first endpoint of any later pair there are two good pending values plus rejection. All other cuts have at most three states.

### Binary instructions actually attain the bit bound

The implementation provides an executable register schedule, not just a marker-state count.

For a first endpoint, CopyFlash stores its value in a public, predetermined free cell. For the second endpoint, XorFlash writes the disagreement bit into that same cell. The flash is then closed. Not turns the stored disagreement into equality.

The first completed pair's cell becomes the running conjunction flag. For later completed pairs, And combines their equality bit into that flag and Clear releases the comparison cell. All addresses are determined by the native order; there is no source-dependent unrecorded pointer and no extra scratch bit.

Before any complete pair, there are \(u_t\) pending cells. After one exists, the schedule needs the pending cells plus one flag, namely \(u_t+1=\lceil\log_2(2^{u_t}+1)\rceil\) cells. It therefore fits the exact global binary lower bound. Binary states with a false flag may redundantly retain pending values; this does not change the optimal cell count. The optimal marker construction merges those states into one rejecting mark.

For \(m\ge1\), this schedule performs:

- \(m\) CopyFlash writes;
- \(m\) XorFlash writes and \(m\) Not writes;
- \(m-1\) And writes and \(m-1\) Clear writes.

The total is \(5m-2\) write instructions, plus the declared initial reset. Each bit read and cell instruction is separately chargeable. No minimum-write claim is made.

The symbolic checker proves that each pending cell equals its named original endpoint and that the flag equals the conjunction of the original completed equalities. It checks unused cells are zero, addresses fit, and no flash is read again after its capture window.

### A same-capacity medium can still be insufficient

Take two compulsory flashes \(a,b\), route \(F=a\oplus b\), and a single binary cell. Permit only Keep and CopyFlash, with a preinstalled capture rule allowed to choose one of them using the old cell and the **currently visible** flash. The selected instruction, slot and actuation history do not survive.

A one-bit frozen parity record exists. Nevertheless this medium cannot compute it.

After the first flash, the two first-bit values must produce distinct stored states, since the common suffix \(b=0\) requires opposite routes. Keep/Copy force those states to be 0 after \(a=0\) and 1 after \(a=1\): with initial cell 0, a zero flash cannot produce 1; with initial cell 1, a one flash cannot produce 0. Distinguishability fixes the other case.

Then history 00 must finish in state 0, and history 11 must finish in state 1. Both require route 0, forcing both final state decoders to choose 0. The odd-parity histories cannot then choose route 1. This proves impossibility even under the stronger current-flash-conditioned choice of instruction, and therefore also under pre-flash-only instruction choice.

Two cells attain the task by copying \(a\) and \(b\) into different cells and using their parity for the final action. Alternatively, one cell initialized to 0 and an added XorFlash primitive attains it. The delivered exact local-update synthesizer exhausts the six reachable one-cell update-effect policies, checks a collision for each, and synthesizes both repairs from the raw parity task.

This is an obstruction to legal updates, not to the number of abstract record states.

### Changing when the gate unlocks also changes memory

If the native law permits opening immediately when a mismatching pair has been detected, alternating equality can use one data bit. Retain the first endpoint, compare the second in that cell, and, on disagreement, immediately choose panel 0. On agreement, continue to the next pair. If all pairs agree, choose panel 1.

This removes the need to carry a rejecting state through later reads. It is an adaptive action consequence, with a different access law and potentially fewer acquisitions. One bit is still necessary after a first endpoint by the common-suffix witness.

The public native position and the possibility of early termination remain declared channels and apparatus. The statement is one extra data cell with that public phase, not one bit of total machine state. The general mixed construction uses the end-only law; the early-release fixture is a separately checked control.

## 7. Derive the inspection order from the permitted access law

A supplied order is not the only case. The order compiler accepts raw equality syntax and a native law allowing one conveyor permutation to be loaded **before any observation**, subject to public precedence edges. The loaded order is immutable during the run. Equality pairs must partition the native variable list for this order constructor.

For a consumed set \(S\), derive \(u(S)\), \(c(S)\) and

\[
W(S)=2^{u(S)}+\mathbf1[c(S)>0].
\]

The objective is the maximum width along a legal order. For a general precedence relation, let \(B(S)\) be the smallest possible peak from the legal prefix set \(S\) onward. Then

\[
B(S)=
\max\left(
W(S),\;
\min_{v\text{ legal next}}B(S\cup\{v\})
\right),
\qquad
B(V)=W(V).
\]

The recurrence considers every lawful next variable and strictly enlarges \(S\). It derives an optimal order and a table certifying the lower bound. The checker verifies every reachable legal prefix set, every recurrence value, the chosen successor and the resulting stream certificate.

With no precedence constraints, read each equality pair consecutively. For at least two pairs, three states are both sufficient and necessary: if the first two reads belong to different pairs, the width is already four; if they finish one pair, the first read of the next pair has width three. The construction is direct. A forced total order also needs no ideal-table search.

For arbitrary precedence constraints the exact table can be exponential. That is stated in the API and report. The constructor is optimal among orders that the native law permits loading before observations. It does not claim optimality for adaptive rescheduling during a run: a source-dependent set of unread sites could itself convey history, requiring a different state and cost model.

The 100-pair unconstrained example derives a 200-read order with three marker states, without enumerating assignments or orders. Small precedence cases are independently compared with every legal permutation.

## 8. Compose the mechanisms without retaining earlier decisions

The native subject grammar uses three constructors:

\[
\mathrm{Leaf}(z),\qquad
\mathrm{Replica}(m,r,\mathrm{Child}),\qquad
\mathrm{StreamSelect}(F,\mathrm{Access},\mathrm{Child}).
\]

At each nonterminal stage, every child has the same remaining public type.

For Replica, a designated support of size \(r\) forces the marked child denotations to equal the parent denotation. For StreamSelect, there are two child records and the parent denotes child \(F(w)\). Their denotations are independently variable. Membership supports and stream words at later stages remain admissible independently of safe earlier observations. The entire finite native instance is fixed before the controller acts.

Both entry operations delete siblings and rebase a still-sealed child. They reveal no payload and preserve no previous site or path label. Only Leaf reveals a bit.

**Theorem 3.** For a homogeneous finite sequence of these constructors, with the stated independence and no premature payload access, the exact peak number of marker states is

\[
M_{\mathrm{peak}}=\max\bigl(\{1\}\cup\{M_i:\text{local replica or stream stage }i\}\bigr).
\]

A bare Leaf therefore needs one possible decision state, or zero data bits, while its native answer remains visible. A further answer-only handoff adds the final two-state requirement described in Section 5.

**Upper bound.** At each entry boundary maintain

\[
D(\text{current subject at its entry})
=
D(\text{original root}).
\]

A replica capture certifies that its chosen child's denotation equals the parent denotation. A stream capture derives \(F(w)\), whose chosen child's denotation equals the parent by the native task law. Entry therefore preserves the invariant. The old selection mark may be overwritten before the next capture, since that equality now suffices for the remaining task. Reuse one marker with the maximum local capacity. Leaf returns the desired original bit.

During capture, the original membership or word may already have been erased. The proof then uses the record predicate relating initial and current states; it does not pretend that the erased current native state alone still defines the old parent denotation.

**Lower bound.** Fix any reachable safe past. The next support or stream word ranges freely over its admissible values, and no payload has been observed. At a replica stage, a record with too few states permits too few port choices, so a support can avoid them all. Keep the entered unmarked child identical while varying the original bit and erased marked children.

At a stream stage, too few states merge two prefixes with distinct residuals. Give them the same separating suffix and identical child records with denotations 0 and 1. Their identical next choice reaches the same child, but their parent denotations differ. Identical selected child records force every later observation to agree. No later controller repairs either loss.

Thus every local lower bound applies after a safe past, and their maximum applies to the entire grammar. This argument depends on homogeneous public types, free later control data and sealed entries. If early entry revealed the answer or retained a source-dependent site label, its premises would fail and that changed law must be analyzed anew.

The composition uses equality of denotations, not pointer identity or a runtime copying operation. Distinct child records may denote the same bit. The physical instance may be large; only the record and protocol construction avoid enumerating it.

## 9. Before/after drawings and an unfamiliar fresh-reader trace

The main input has three native stages:

1. Replica with \(m=5,r=3\), hence three decision states.
2. Equality of two three-bit words read in blocks, hence eight states.
3. Replica with \(m=3,r=2\), hence two states.
4. Terminal Leaf.

The derived peak is eight marker states, or three binary cells if an adequate encoding medium is used. [Q163-staged-inspection.svg](Q163-staged-inspection.svg) shows the initial laws, consumed readings, surviving marks and destructive entries. [Q163-staged-inspection.html](Q163-staged-inspection.html) provides a current-state-only handoff interaction.

The native fixture is independently generated with seed 16003, then evaluated by the native denotation evaluator. Its original value is 1. The compiler sees only the raw type and laws, not this instance's support sets, words, payloads or winning path.

The audit trace is:

| Stage | Flashes, visible only during capture | Surviving mark at fresh handoff | Its native meaning | Derived action |
|---|---|---:|---|---|
| Replica \(5,3\) | \(0,0,1,1,1\) | 2 | Port 2 was certified equal in the original support relation | Enter port 2 |
| Equality | \(a=(1,1,0)\), then \(b=(1,1,1)\) | 1 | Final residual is false | Enter port 0 |
| Replica \(3,2\) | \(0,1,1\) | 1 | Port 1 was certified equal in that stage's original support relation | Enter port 1 |
| Leaf | 1 | Native answer display | Remaining denotation equals original root denotation | Report 1 |

During the equality stage, after successive flashes the marker codes are

\[
1,\ 3,\ 3,\ 1,\ 0,\ 1.
\]

The same numeric mark has different meanings at different public cuts. For example, after the third flash, mark 3 records the pending expected values \(1,1,0\). At EOF, mark 1 is the rejecting residual. The generated stage legend supplies those meanings; the public phase is essential and explicitly charged.

The selecting reader at each entry sees none of the flash column above. It sees only the current phase, current marker and canonical sealed ports. The trace column is additional audit retention.

### Attained costs for this fixture and protocol

| Resource | Count or capacity |
|---|---:|
| Compulsory binary acquisitions | 14 |
| Installed capture-transfer evaluations | 14 |
| Destructive sealed entries | 3 |
| Terminal Leaf acquisitions | 1 |
| Peak source-dependent marker states | 8 |
| Equivalent binary capacity with permitted updates | 3 cells |
| Physical marker scaffold | 8 positions |
| Marker initializations | 3 |
| Further marker placements, worst case | 8 |
| Total marker placements, worst case | 11 |
| Marker-directed handoff decisions | 3 |
| Final answer readback | 1 |
| Public macro boundary positions | 18 |
| Public position advances | 17 |
| Binary counter capacity for those positions, if implemented as a counter | 5 cells |

The 18 boundary positions are the 14 capture boundaries plus three entry advances and the initial boundary. Transient flash/capture control is declared separately from this macro counter. If public position is maintained by a separate counter instead of native mechanical position, its 17 advances also incur the specified counter-update cost. The marker transfer performs its fixed rule at every capture; its static program or legend is also installation material. A final saved-answer handoff would add the corresponding answer-capture operation; the displayed main fixture reports directly from Leaf.

Changing only the native access law so an order may be loaded before observations derives consecutive equality pairs. The middle requirement becomes three states, so the whole subject needs \(\max(3,3,2)=3\) states, or two binary cells. The number of compulsory readings and destructive entries remains the same; there is one additional public order-loading operation. The changed source and plan are supplied.

## 10. What can be discarded, and what a witness proves

The derived records discard distinctions by a proved continuation property.

In the replica stage, supports \(S=\{0,1\}\) and \(S'=\{0,2\}\) may both be encoded as “enter 0.” Entry 0 is safe under both. Entry 1 distinguishes their universal safety: it is certified in \(S\), but its unmarked child in \(S'\) can be held fixed while the target changes. The winning policy need not preserve that unused action distinction.

In a grouped equality stream, first-word prefixes \(00\) and \(01\) cannot be merged. The common future second word \(00\) makes equality true for the first and false for the second. With common payloads \((0,1)\), the required routes and answers differ. The delivered witness records the two native pasts, one common suffix and their differing required actions.

All completed mismatches can be merged into the false residual: no unread suffix changes the route from 0. All remaining differences among those pasts are irrelevant to the chosen continuation.

These are claims about correct construction and lawful updates. After all original evidence is destroyed, an arbitrary altered mark cannot authenticate its own capture history. Two different past executions can end at the same physical display, including one with a falsified update. The public proof and checker certify the installed protocol; a historical audit requires an additional retained transcript, protected log, or trusted execution assumption. The delivered trace is such extra evidence, not a free part of the minimal record.

## 11. Comparisons with the supplied baselines

### Ordinary fixed-source sensing

If readings do not destroy the source and can be reacquired, a discarded value may be read again, paying another acquisition. The lower bounds here exploit native impossibility of reacquiring erased selector, support or stream cells, and deletion of alternative payloads. The same question under a reread or reversible-access law is a different optimization problem.

### One-shot coding with side information

For a fixed final release \(r\), let \(h\) denote a complete pre-release observation history. First require that each \((h,r)\) determine its answer. If this fails for one history, no record of that history can fix it. Otherwise join two histories when some common release value requires different answers. A record is sufficient exactly when no adjacent histories receive the same code: necessity follows from identical code and release, and sufficiency follows because each code/release pair has one required answer.

That argument concerns a frozen encoder with access to \(h\). It leaves two decisions open here: which release action to choose, and whether the encoder can be implemented as earlier readings vanish. Continuation covers resolve the first for the panel class. Residual updates and explicit instruction checks resolve the second for the stream class. The three-mode example also shows why substituting pairwise common-action compatibility for fixed-release confusability is invalid.

The supplied Q165 report already states the self-loop obstruction and warns that a snapshot encoder needs transition-compatible updates. This resolution supplies native structural compilers and physical implementations for the present staged classes; it does not claim those cautions as new results. [R2]

### Full-history belief-state planning

A belief planner can derive possible native states from a retained observation/action history, then select a winning action. Its use is valid if that history or an implementable sufficient summary is available. It does not itself establish a bound on the record surviving the specified handoff.

The supplied selection-tracking engine takes finite motion and observation data and separates perfect-recall planning from bounded-register searches. Those inputs and memories are explicit. The present constructors additionally derive native record meanings, legal capture updates and selected branches from raw Boolean tasks or replication laws. [R1]

### Bounded-controller synthesis

A finite controller search can enumerate state assignments, permitted updates, actions and decoders once the finite native transition law, channels, action bounds and costs are specified. Section 3 explains the corresponding certificate. Q165 states this baseline, and the supplied stream local-update diagnostic implements a small exact instance. [R2]

The structural gain is concrete: the million-port replica construction uses a cardinality argument instead of enumerating supports; equality widths and register schedules use the task's matching relation instead of enumerating input histories; free-order equality uses an analytic lower bound rather than searching permutations. General Boolean residual construction and general precedence optimization remain exponential.

### The single prescribed-release rank result

The earlier Q163 deliverable derives a minimum retained dimension for linear information and one prescribed final release. That result remains valid in its declared setting. It does not choose between destructive release actions and does not by itself establish streaming update realizability. The selector, continuation-cover and legal-update results address those additional dependencies. [R3]

## 12. Changes in task, law and description

The delivered change-analysis fixtures use the same six grouped source bits and compulsory readings:

| Requested route statistic or native change | Peak marker states | Reason |
|---|---:|---|
| Equality of all three pairs | 8 | All three first-word bits remain pending |
| Equality of only the first pair | 2 | The other variables do not affect the task |
| Constant true | 1 | No source-dependent decision distinction |
| All-pair equality, freely preloaded order | 3 | Read matched endpoints consecutively |
| Consecutive equality with early gate access | 2 | Act on rejection immediately |
| Same selector values, selector moved after commitment | Impossible | Required payload can be deleted before its selector is available |
| Same parity task/capacity, add XorFlash | Feasible with one cell | Update palette can now realize the residual transition |

Changing the task need not reduce compulsory acquisition when the native law still requires every reading. The report separates that fixed cost from reduced storage.

Renaming variables bijectively, reordering conjunction syntax, adding copy gates or reassociating conjunction leaves the recognized equality relation and residual widths invariant. The integration checks also run a raw gate-DAG version through order synthesis. These tests concern denotation-preserving descriptions; no claim is made that the compiler recognizes every semantically equivalent Boolean circuit without further reasoning.

### Recognition and exclusions

A designer can recognize the structural scope from native terms:

- Panel values and targets are finite Boolean syntax with the declared independent mode/payload assignments.
- Replica flags designate a support of known size, with a one-way equality guarantee on marked child denotations.
- Stream input cells are independent bits, consumed once; the task is Boolean syntax. The scalable case is a recognized disjoint matching of equality constraints.
- Order synthesis requires a before-observation permutation loader with public acyclic precedence rules.
- Composition requires homogeneous next types, no payload at internal entry, canonical rebasing and independently admissible later control data.
- The medium must supply the exact capture operands and instructions used in the generated certificate.

The constructors reject unsupported capture/access laws, malformed sources and mismatched certificates. The generic residual compiler has an explicit size limit rather than silently assuming unlimited enumeration. Arbitrary adaptive order changes, correlated hidden-source constraints, noisy readings, heterogeneous source-dependent public shapes and arbitrary computational dynamics require a new native analysis; the stated optima do not cover them.

These are stated boundaries of the proved methods, not unresolved steps in their implementations.

## 13. Reproduction, evidence and issue closure

All Python implementations use the standard library. The interactive model and its tests also use Node.js. From the extracted artifact directory:

~~~sh
python3 verify_all.py
~~~

To regenerate the source fixtures and drawings as well:

~~~sh
python3 verify_all.py --regenerate
~~~

The README gives individual compile/check commands. Generated JSON plans record source fingerprints, record meanings, actions, capacities, costs and proof certificates. The verification runner exercises the native devices, including runs without audit sinks, and writes its actual results to [verification.json](verification.json).

The verification includes every read order through three equality pairs, generic raw circuits, common-future separation witnesses, early-release runs, exact local-update obstructions, native-expression comparisons for small replicas, brute-force comparisons of small precedence optima, mixed fresh-reader executions, and rejected illegal actions or corrupted certificates. The large structural cases demonstrate construction without assignment enumeration. The theorems, rather than those finite samples, establish the parameterized guarantees.

The JavaScript model tests compare each exposed handoff with the generated native trace and reject unlawful out-of-phase operations. A separate minimal-DOM harness executes the self-contained HTML's actual initialization, rendering and event handlers. It does not test a browser engine's CSS layout. Both static SVG/PNG layouts were visually inspected. The drawings are audit explanations; the interactive model exposes only the current view.

| Request issue | Resolution |
|---|---|
| Derive the sufficient record from native laws | Continuation columns and residuals are outputs of raw-expression interpretation; replica and equality reductions use native constraints |
| Derive capture updates and actions together | Every selected continuation has an implemented transfer and checked meaning |
| A remembered distinction must alter the next action | Early selector, every replica entry, stream-selected entry, and early mismatch release |
| Distinguish action memory from answer memory | Selector versus masked-panel example |
| Avoid an all-actions requirement | Direct-panel and overlapping-support examples |
| Pairwise compatibility is not enough | Three-port cover obstruction |
| Separate frozen coding from implementability | Grouped equality and restricted Keep/Copy parity |
| Scope the impossible guarantee over all allowed policies | Selector collision, cover lower bound, support-avoiding set, residual witness, exhaustive update obstruction |
| Give attainable partial guarantees and changes | Exact possible-answer sets; reordered access; increased capacity; added update primitive |
| Derive an inspection order | Native precedence optimizer and direct unconstrained construction |
| Two materially different native mechanisms | Vanished certification relation versus consumed task arguments |
| Fresh reader and changing native subject | Homogeneous composition, sealed rebasing, current-view HTML and trace |
| Charge channels and costs | Marker, transient flash, public phase, static program, access, writes and readback are explicit |
| Compare existing methods honestly | Section 11, including limitations already stated in Q165 |
| Complete executable deliverable | Four compilers/checkers, integration runner, interactive model tests, source fixtures and generated plans |

All requested issues are resolved within the explicit native classes and obstruction scopes above. No missing implementation, supplied sufficient game, uncharged observation transcript, or empirical optimum is used to establish those claims.

## References

**[R1]** AHartNtkn, DiagramaticMaximaliism, selection-tracking engine and README at commit e466b5a. [Pinned source](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/e466b5a/tools/engines/selection_tracking). Used for the comparison with specified-observation planning and bounded registers.

**[R2]** Q165 artifacts at commit e466b5a, especially the distinctions between native conversion, snapshot conflict coloring, online update compatibility and bounded finite-controller repair. [Pinned archive](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/docs/research/responses/pending/Q165-artifacts.zip). The inspected archive's Git blob SHA-1 is 9af046a0244fbcf88e71a322214769eefa0dca23, matching the pinned repository blob. Its report was read for these comparisons.

**[R3]** Earlier Q163 single-release construction and proofs. [Pinned archive](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/docs/research/responses/pending/Q163-reproducible.zip). This staged resolution extends the design question to acquisition-controlling records and online realizability; it does not replace that result's proof.

**Executable evidence.** [branch_method.py](branch_method.py), [stream_method.py](stream_method.py), [order_method.py](order_method.py), [mixed_subject.py](mixed_subject.py), [verify_all.py](verify_all.py), and [verification.json](verification.json). Every new theorem in this report is proved above and has a corresponding executable construction or counterexample check.
