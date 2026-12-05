# Q172 — Discovering activities from semantic and operational evidence

## Resolution

There is a constructive answer for a finite, effective brief with stated access and resource bounds. It derives activities from two permitted general interests—recovering information and reducing actual work—without receiving a list of particular tasks. It produces:

1. distinctions that the available evidence actually lets a reader recover;
2. the finest such semantic distinction that readers in every selected presentation can recover;
3. cheaper native procedures with the same required semantic effect;
4. native readers, figures and complete cost conditions for those offers; and
5. a discriminating question or an impossibility certificate when the received evidence does not determine an offer's validity.

There is no unrestricted procedure that selects the uniquely meaningful activity from the mathematical subject alone. Three exact obstructions must be distinguished: an observation can erase a distinction; implementation evidence can leave different operational contracts possible; and user interests can leave multiple activities incomparable. Unrestricted program descriptions also prevent a terminating complete discovery algorithm.

The results below settle these boundaries and exercise one rule on the five-cycle control, an added constructor, and a quotient that forgets a production witness. The examples are stipulated mathematical instruments, not empirical claims about actual equipment.

## 1. What a usable brief must supply

### 1.1 Semantic situations and native access

A semantic situation is an element of a specified set \(S\). Depending on the subject, this can be a value, a start/end pair, or a transformation together with its relevant side effects. The choice must describe what the subject regards as significant; it must not silently discard a behavior needed for an eventual substitution.

For each presentation or facility \(i\), specify:

- a set \(H_i\) of admitted native instances or execution histories;
- a justified semantic map \(\sigma_i:H_i\to S\);
- the information \(b_i(h)\) already available to the intended reader;
- the permitted inspections, constructors, actuators and recording operations;
- their outcomes, enabling conditions and resource costs; and
- when evidence can be recorded and who can subsequently read it.

The designer may know the complete transition tables while the eventual reader can inspect only a counter or a final state. Those are different access rights. A proof that \(\sigma_i\) exists does not give the reader a free implementation of \(\sigma_i\).

For a claim applying to all presentations, restrict \(S\) to the declared common coverage and require each \(\sigma_i\) to be onto it. If the presentations cover different semantic situations, state the coverage restriction instead of treating missing inputs as translated inputs.

A semantic correspondence may be certified from equations, a model isomorphism, an interpretation, or checked tables. It is **not** supplied as a correspondence between already chosen activities. Checking or discovering it has a cost. On finite domains, every proposed map and its required commuting equations can be checked. Searching all possible maps is possible but must also be charged. For general programs, equivalence is not automatically decidable.

### 1.2 Broad interests, not named tasks

Adopt the two interests explicitly permitted by the request:

**Information:** resolve distinctions left undecided by the currently available information.

**Work:** perform a required semantic effect using fewer actual resources.

These do not specify “recover the initial phase,” “identify the last action,” “construct a number,” or “audit cancellation.” Those activities will be consequences of the native data and the generated comparisons.

Neither interest implies that every additional distinction is worth its cost. Unless the user supplies weights, budgets or a workload, retain resource vectors and incomparable alternatives. “Warranted” below means a correct, feasible offer with a demonstrated information gain or resource improvement under its stated interest. It does not mean that the user must prefer it.

### 1.3 Effective scope

For exhaustive discovery, require finite instance tables or a finite faithful abstraction; finite alphabets of native instructions and observable outcomes; bounds on program length, interaction length and retained state; and a decidable verifier for the admitted semantics and costs. An abstraction used for this completeness claim must preserve and reflect legality, equality of observable transcripts, the promised semantic effects and every charged resource quantity on all admitted bounded executions.

If some implementation facts are unknown, use a finite set \(W\) of compatible operational contracts. A supplied theorem may describe an infinite family instead. A finite sample does not establish an arbitrary global contract: the claim must either be limited to that sample or rely on an additional model/certification premise.

The available figure language also needs a finite bound for a claim of exhaustive display synthesis. The information theorems do not need a particular graphic style. Operational cost claims do.

## 2. Exact recoverability and a generated common activity

Write \(\ker f\) for the equivalence relation \(x\sim x'\iff f(x)=f(x')\).

### Theorem 1 — What a native reader can recover

Let \(o:H\to O\) be the observation actually available after executing an allowed observation protocol. An exact answer \(f:H\to A\) has a reader \(d:O\to A\), with

\[
d(o(h))=f(h),
\]

if and only if

\[
\ker o\subseteq\ker f. \tag{1}
\]

**Proof.** Equal observations receive equal answers from every deterministic reader, proving necessity. For sufficiency, assign \(d(y)=f(h)\) for any \(h\) with \(o(h)=y\). Condition (1) makes this assignment independent of the chosen \(h\). Finite tables compute it directly. On infinite domains this argument establishes a function, not necessarily a computable or inexpensive function. \(\square\)

Randomization cannot make an exact answer differ on identical observations with certainty. An approximate answer would require a different acceptance and error contract.

This theorem supplies both a positive certificate and a concrete negative certificate: two admitted native instances with equal observations and unequal required answers.

### 2.1 Discovering an activity instead of receiving \(f\)

Enumerate the allowed observation and retention protocols. A protocol's transcript \(o(h)\) induces a partition of the admitted native instances. Where the baseline can be retained, use the full observation \(o(h)=(b(h),t(h))\), charging its retention and access. If

\[
b(h)=b(h')\quad\text{but}\quad o(h)\ne o(h'), \tag{2}
\]

the full observation strictly refines the baseline partition. It therefore generates an information offer: identify the corresponding transcript class, or an explicitly computed coarsening of those classes. If retaining the baseline is unavailable or violates the budget, (2) establishes a gained distinction but not a monotone refinement; also report any distinctions lost.

There is no preselected list of answer predicates. Every finite answer function induces a partition, so enumerating the coarsenings covers every exact finite answer obtainable from that transcript. Native labels can give a generated partition a readable name, but the certificate is the partition and its reader, not the name.

This rule does not manufacture information by drawing it. A renderer is another function of observations, and therefore cannot separate an equal-observation pair.

### Theorem 2 — Finest common semantic readback

Choose one feasible observation protocol \(o_i:H_i\to O_i\) for each presentation. Define \(E\) to be the smallest equivalence relation on \(S\) containing every pair

\[
\bigl(\sigma_i(h),\sigma_i(h')\bigr)
\quad\text{such that}\quad o_i(h)=o_i(h'). \tag{3}
\]

Then the quotient map

\[
q:S\longrightarrow S/E \tag{4}
\]

has an exact native reader in every presentation. Moreover, every other semantic answer \(f:S\to A\) readable through every \(o_i\) factors uniquely as

\[
f=\bar f\circ q. \tag{5}
\]

**Proof.** For an attainable observation \(y\in O_i\), define
\[
d_i(y)=[\sigma_i(h)]_E
\]
using any \(h\) with \(o_i(h)=y\). Equation (3) makes this independent of the choice, and \(d_i o_i=q\sigma_i\). If \(f\) is readable through every \(o_i\), it is equal on each generating pair in (3), hence on their equivalence closure. Thus it factors through \(q\). Surjectivity gives uniqueness. \(\square\)

The concrete generated activity is **identify the common distinguishable semantic class**. Comparing it with \(b_i\) determines which previously unresolved distinctions it adds. The common identification is derived after the access protocols are chosen; it is not a task correspondence given to the algorithm.

The equivalence closure in (3) is essential. Suppose one facility distinguishes \(\{0,1\}\mid\{2\}\), and another distinguishes \(\{0\}\mid\{1,2\}\). A person with either facility alone can recover only a constant common answer: \(0E1E2\). Intersecting the two equivalence relations would incorrectly grant the person both facilities at once.

An operation on \(S\) need not induce an operation on \(S/E\). Such an operation is well-defined exactly when it preserves \(E\). The construction therefore produces a readable partition, not automatically an operation-respecting summary. A figure may draw a deterministic edge between quotient classes only after this additional condition is checked. Otherwise show a relation, retain more state, or omit that claimed operation.

### 2.2 Unknown implementations require uniform readers

For uncertain implementation \(w\in W\), use the disjoint union of its admitted native instances. Apply (3) also across different \(w,w'\) whenever the same facility's **same deployed protocol** produces the same observable transcript. Its decoder must then work without knowing which implementation is present.

This enforces \(\exists d\,\forall w\), not merely \(\forall w\,\exists d\). Alternatively, perform a justified clarification first and charge it; then deploy the reader selected by its answer.

### 2.3 Cost is a separate certificate

Theorem 2 proves that a common answer exists. It does not prove a free semantic translation, lookup or figure interpretation. Each offered reader must implement \(d_i\), and its ledger must include native inspections, any conversion, rendering and answer extraction.

A finer partition is informationally sufficient for a coarser one. It does not operationally dominate it until an implementation of the quotient decoder, with its computation and storage cost, has been charged. This prevents a large precomputed table from being treated as free.

## 3. Discovering work offers

Enumerate the feasible native procedures, with their actual enabling conditions and costs. Group them by **equal required semantic effect**. The required effect can be a start/end relation or a transformation on all admitted starts; it must also preserve every side effect or intermediate constraint declared relevant.

Within each group, compare procedure costs. If \(p\) and \(p'\) have the same required effect and \(p'\) is cheaper in a named resource, the pair generates the offer:

> Achieve this effect by \(p'\), with this resource saving and these additional costs.

The target effect is obtained from the procedure table. No “go from this state to that state” task list is supplied beforehand. On a finite transition graph this is simply comparison across all reachable start/end pairs. If the user needs an input-dependent strategy, include its inspections and branching in the native program grammar.

For cost vectors use componentwise comparison, or report the exact tradeoff. A one-call saving is not automatically a saving in a sum of calls, CPU time, log writes and display reading. A weighted total is justified only after the weights are supplied.

The actual reusable plan must be given. An existential statement that there is a cheaper plan for every input is not a reader or a planner.

### Theorem 3 — Finite discovery and its completeness boundary

Under §1.3, exhaustive simulation and finite comparison compute:

1. every local distinction achievable by a bounded permitted protocol;
2. every common semantic answer achievable by a tuple of those protocols, up to renaming answers;
3. every strict cost improvement between the bounded permitted procedures; and
4. every valid bounded figure/readback implementation of those answers and procedures.

For (2), compute (3), then enumerate the coarsenings of \(S/E\), checking their actual display/readback implementations. For (1), do the corresponding construction on native instances relative to \(b_i\). For (3), compare procedures within equal-effect classes. Reject a claimed answer by an equal-observation counterexample, an illegal native step, an incorrect semantic effect or a failed budget inequality.

**Proof.** The stated bounds make the relevant program and table sets finite and effectively enumerable. Simulating each program on each admitted native instance decides legality, outputs and charged resources. Theorems 1–2 decide answer feasibility. Every finite output function induces one of the enumerated partitions; every admitted procedural alternative appears in the program enumeration; every admitted display appears in the bounded display enumeration. Thus every offer in the stated class is found or has a failed verification condition. Conversely, an accepted program and its table checks provide the required native implementation. \(\square\)

This is completeness for the two adopted interests and the declared instruction/figure language and bounds. It is not a theorem that all human interests reduce to these two interests, or that a bounded search exhausts unbounded programs. Exhausting a runtime budget before exhausting the finite search yields an incomplete search, not a negative result.

### 3.1 What is charged for discovery

Let \(s=|S|\), let \(N\) be the total number of native rows over the selected facilities and compatible worlds, let \(R_i\) be the number of bounded observation protocols for facility \(i\), and let \(P\) be the number of bounded action procedures. Let \(L\) bound the simulated primitive steps, including the bit operations actually charged by the model.

Direct simulation uses at most
\[
O\!\left(NL\left(\sum_i R_i+P\right)\right)
\]
primitive simulator operations, apart from explicit syntax generation. After observations are tabulated, a deliberately loose bound for constructing all common partitions is
\[
O\!\left(\left(\prod_iR_i\right)N^2\right)
\]
equality/union operations. Enumerating common semantic coarsenings can introduce a factor of the Bell number \(B_s\le s^s\). Local native provenance can require \(B_{|H_i|}\) partitions even when \(S\) is a singleton; \(B_N\le N^N\) is a loose uniform bound. If \(D\) bounded rendering/readback programs are tested for each candidate, multiply by their explicit verification cost; it is not absorbed into a zero-cost lookup. Direct pairwise procedure comparison adds \(O(P^2N)\) table comparisons. Bit-string equality and table addressing must use their real implementation costs.

These bounds are intentionally exhaustive, not an efficiency claim. The cases below have direct algebraic solutions that replace the exhaustive search. Finding an optimal native route in a finite five-state graph does not require enumerating arbitrary graphics.

### 3.2 Evidence preservation and repeated use

For an offer used on \(m\) instances, keep the ledger

\[
C_{\rm total}
=C_{\rm correspondence}
+C_{\rm search}
+C_{\rm figure}
+\sum_{j=1}^{m}
 \bigl(C_{\rm acquire,j}+C_{\rm preserve,j}+C_{\rm translate,j}
       +C_{\rm read,j}+C_{\rm act,j}\bigr). \tag{6}
\]

Additive coordinates such as calls and writes use the sum. Peak simultaneously live storage uses a maximum over the actual schedule, including overlapping input, log and figure storage. If different facilities require different ledgers, retain each one.

A paid-once improvement with scalar setup difference \(A\) and scalar per-use saving \(\delta>0\) pays for itself exactly when \(m\delta>A\). This scalar inequality applies only to commensurate costs or stated weights. Without them, retain the vector.

Recording must happen before an erasure. Installing a recorder now does not restore a fact that an earlier unrecorded execution lost.

## 4. Exactly what additional evidence is needed

### 4.1 Implementation ambiguity

After generating a finite catalogue of full offer implementations, let
\[
v(w)=(v_1(w),\ldots,v_k(w))
\]
be their exact warrant profile in compatible implementation \(w\). Each entry records the requested verdict—legality, correctness and the specified resource inequality. The offers and these tests have already been constructed by §§2–3.

If \(v(w)\ne v(w')\) although the received evidence admits both \(w,w'\), that evidence cannot determine the profile. Any purported deterministic decision receives the same input in the two cases. This is an exact obstruction, not a request for unspecified “more context.”

This does not block every offer. If \(V(w)\) is the set of valid full program templates in world \(w\), the robust offers are \(\bigcap_{w\in W}V(w)\). Each template includes the same deployed reader or plan. The cycle's initial-phase activity survives while its shortcut and provenance offers can remain conditional.

### Theorem 4 — Weakest information for an exact verdict

An additional answer \(e:W\to E\) determines the exact profile if and only if

\[
\ker e\subseteq\ker v. \tag{7}
\]

Consequently \(W/\ker v\) is the coarsest sufficient answer, up to recoding.

**Proof.** Apply Theorem 1 to \(e\) and \(v\). Any sufficient answer must separate implementations with different profiles. Reporting their profile class separates no others. \(\square\)

For one particular offer, \(v\) can be its Boolean warrant verdict. This can require less information than determining every offer's status.

### 4.2 Weakest information need not be a feasible or cheapest experiment

Suppose a finite catalogue of feasible, repeatable, non-destructive deterministic implementation tests is \(t_1,\ldots,t_r\), with \(t_j:W\to Y_j\) and positive scalar costs \(c_j\). Exact clarification is possible precisely when
\[
\bigcap_j\ker t_j\subseteq\ker v. \tag{8}
\]
Necessity follows because identical outcomes for every feasible test remain indistinguishable under any adaptive test strategy. Sufficiency follows by running every test and using the resulting outcome vector.

The cheapest worst-case adaptive strategy can be computed over subsets \(U\subseteq W\):
\[
C(U)=
\begin{cases}
0,&v\text{ is constant on }U,\\
\displaystyle\min_{j\text{ splitting }U}
\left(c_j+\max_{y:\,U_{j,y}\ne\varnothing} C(U_{j,y})\right),
&\text{otherwise},
\end{cases} \tag{9}
\]
where \(U_{j,y}=U\cap t_j^{-1}(y)\), and the minimum of the empty set is infinity. A splitting test has at least two nonempty outcomes. Every child is smaller, so the recursion terminates.

**Proof of optimality.** An optimal nontrivial decision tree begins with some splitting test. Its worst remaining cost is the maximum optimum among that test's possible outcome sets. Conversely, any selected test followed by optimal child trees realizes the displayed cost. Induct on \(|U|\). \(\square\)

Destructive tests or state-dependent availability require an expanded state describing the test history and remaining facilities. Equation (9) does not silently assume such tests are reusable.

This produces a question from the particular disagreement in warrants. It is not a fixed questionnaire. If (8) fails, name the indistinguishable implementations and the unavailable observation boundary.

### 4.3 There need not be one weakest answer for selecting *some* good offer

Let \(W=\{1,2,3\}\), with acceptable offers
\[
A(1)=\{a\},\qquad A(2)=\{a,b\},\qquad A(3)=\{b\}.
\]
Either partition
\[
\{\,\{1,2\},\{3\}\,\},\qquad
\{\,\{1\},\{2,3\}\,\}
\]
permits a valid selection. Neither partition is coarser than the other. Their only common coarsening identifies all three worlds, where no offer is acceptable everywhere.

Thus Theorem 4's uniquely coarsest answer is justified for an exact profile or exact Boolean verdict. For arbitrary adequate selection, return minimal feasible tests or an optimum under a specified test-cost model.

### 4.4 Preference ambiguity is different

Take two independent bits \((x,y)\), no prior information, and one-unit probes for either coordinate. With budget one, the generated partitions “read \(x\)” and “read \(y\)” are incomparable. Exchanging coordinates preserves the subject, access and costs while exchanging the offers. A deterministic rule invariant under this symmetry cannot select exactly one of them.

More directly, one user may value \(x\) and another \(y\), while all mathematical and operational evidence remains unchanged. No further instrument measurement determines this preference.

The warranted output is both alternatives, or the precise question “which coordinate's uncertainty matters for this use?” An arbitrary tie-break can select an interface but cannot establish that its purpose was forced.

## 5. Five-cycle control: the stipulated accounting is enough

Let \(A(x)=x+1\bmod5\) and let the source abbreviation \(J\) denote \(A^2\). Compare these certified native implementations:

| Facility | Execution of source \(J\) | Native record | Native actuator calls |
|---|---|---|---:|
| Expansion | \(A;A\) | \(AA\) | 2 |
| Genuine action | \(J\) | \(J\) | 1 |

The transformation equality is identical. The event boundary and costs differ.

### 5.1 A generated activity that survives the change

Suppose the initial phase \(x\) is not observed, the final phase \(y\) is observed, and the native action record \(t\) is available. The semantic situation is the start/end pair \((x,y)\). Existing information is only \(y\), which identifies five possible starts when arbitrary admitted action sequences are possible.

The recorder and certified effects yield
\[
\Delta(t)=\#A(t)+2\#J(t)\pmod5,\qquad
x=y-\Delta(t)\pmod5. \tag{10}
\]
The expansion record has no \(J\) labels. Both native readers nevertheless recover the same semantic start. Theorem 2 yields the complete start/end pair; relative to the already observed endpoint, the added information is the initial phase.

The concrete offer, derived from this endpoint ambiguity, is **recover where this run started**.

For the native records below, the complete reader calculation is:

| Facility | Available record | Final phase | Displacement | Recovered start |
|---|---|---:|---:|---:|
| Expansion | \(AAA\) | 1 | 3 | 3 |
| Genuine action | \(JA\) | 1 | 3 | 3 |

The corresponding figure is a five-cycle with final phase 1 marked and three clockwise advances reversed. The expansion figure shows \(3\to4\to0\to1\); the genuine-action figure shows \(3\xrightarrow{J}0\xrightarrow{A}1\). The recovered phase is 3 in both figures. Figure 1 in the package draws both paths.

The per-instance reader performs one endpoint-field inspection and one inspection/addition modulo five per native record label, followed by a subtraction modulo five. If the design records only \(\Delta\), five retained states suffice, hence three binary bits. Each native event still requires a recorder update. The record cannot simply be discarded and later reconstructed from the endpoint.

This is the core readback cost. The executable's optional diagnostic renderer additionally retains the native word, scans it again to print all intermediate phases, and retains those printed state records. Its ledger lists those operations separately. The three-bit bound concerns the displacement statistic alone, not the complete diagnostic output, a last-action statistic or an event-count instrument.

![Figure 1: two native paths recover the same initial phase](Q172-figure-1-cycle.png)

### 5.2 Offers specific to the genuine native action

The genuine native records \(JA\) and \(AJ\) have the same total effect but different last actions. Their expanded records are both \(AAA\).

The generated information offer is **identify the last native action**. With a genuine-action recorder, the reader inspects the last label. A sequential-only log requires a scan; a documented last-label interface permits one read. For nonempty runs over \(\{A,J\}\), an online last-label recorder needs two retained states. Including the empty run requires a third state.

For expansion, every nonempty native record ends in \(A\). There is no nonconstant “last \(A\) versus last \(J\)” native distinction to recover. The different activity “recover whether the caller wrote \(J\) or \(AA\)” is impossible from that execution record:
\[
o(J)=AA=o(AA),\qquad J\ne AA.
\]
This is Theorem 1's negative certificate. A source recorder before expansion would change the evidence and its cost.

For the work interest, comparison across all start/target pairs gives:

| Clockwise displacement \(r\) | Expansion: minimum calls | Genuine action: minimum calls |
|---:|---:|---:|
| 0 | 0 | 0 |
| 1 | 1 | 1 |
| 2 | 2 | 1 |
| 3 | 3 | 2 |
| 4 | 4 | 2 |

Expansion executes only unit advances, so the minimum is \(r\). With genuine \(J\), use as many jumps of two as possible and, if necessary, one advance: \(\lceil r/2\rceil\). Fewer calls cannot sum to \(r\), and wrapping around would require at least \(r+5\) total advance. This proves optimality.

Thus a route figure gains genuine shortcut edges precisely in the second facility. \(AA\to J\) saves one actual call there. Parsing, planning, displaying the route and reading it remain separate ledger entries.

### 5.3 The decisive extra fact

Under the stipulated two-world control, the exact question is:

> At the billed native-action boundary, does executing source \(J\) produce one \(J\) invocation, or two \(A\) invocations?

A certified native trace and call-counter delta answer this. From one reset phase, compare \(J\) with \(AA\): both finish two phases ahead, but the genuine implementation produces call deltas 1 and 2, whereas expansion produces 2 and 2.

One explicit comparison uses two resets, four call-counter reads (before and after each execution), two endpoint reads, and three source-symbol reads. It executes and records three native events in the genuine facility or four in the expansion facility, and reads the corresponding three or four log entries. Reset, sensor, recording and arithmetic costs are additional coordinates; only the execution-call coordinate is 3 versus 4. A trusted contract may replace this experiment, with its own acquisition/verification cost.

One bit distinguishes the two stipulated contracts and suffices. Zero bits cannot determine a verdict that differs between them.

Outside that two-world promise, invocation cost and record fidelity are separate facts. A source-level logger can print \(J\) while two native actions execute; a genuine \(J\) can be logged indistinguishably from expanded actions. An unexplained printed \(J\) is not evidence of a one-call primitive. A single trial also does not establish input-independent behavior without the contract premise.

This control requires no new optimization method: certified native costing and the observation test already settle it.

## 6. Transfer I: an added constructor

Consider two grammars for natural-number expressions:
\[
t::=Z\mid S(t),\qquad
u::=Z\mid S(u)\mid D(u),
\]
with meanings
\[
\llbracket Z\rrbracket=0,\quad
\llbracket S(u)\rrbracket=\llbracket u\rrbracket+1,\quad
\llbracket D(u)\rrbracket=2\llbracket u\rrbracket.
\]

This is a change in available construction syntax. It is not a claim that doubling is a unary successor term. A definitional extension can instead be stated in an arithmetic signature with addition, using \(D(n)=n+n\). The semantic comparison here needs only the displayed evaluation maps.

The term \(D^k(SZ)\) has \(k+1\) nonzero constructors and denotes \(2^k\). Explicit unary expansion writes \(2^k\) successor symbols. It therefore requires at least \(2^k\) output-symbol writes. “Expand every abbreviation” can destroy a useful input-size advantage.

### 6.1 Genuine doubling derives a construction offer

Facility U starts at zero and permits only \(S:n\mapsto n+1\).

Facility B starts at zero and permits both \(S\) and \(D:n\mapsto2n\). Both are enabled at every admitted state and are certified to cost one actuator call.

Comparing all reachable effects generates the activity **construct the requested value using the fewest actuator calls**. In facility U the cost is \(n\). In B, for \(n>0\), it is exactly
\[
F(n)=\lfloor\log_2n\rfloor+\operatorname{popcount}(n),\qquad F(0)=0. \tag{11}
\]

**Proof.** Let \(t\) be the number of trailing ones in the binary expansion of \(n\). For \(n>0\), increasing \(n\) changes its population count by \(1-t\); its bit length changes by at most one, with that change possible only when all bits are ones. Therefore \(F(n+1)-F(n)\le1\); the transition \(0\to1\) also increases \(F\) by one. Doubling a positive value increases bit length by one and preserves population count, so it raises \(F\) by one. Doubling zero leaves \(F\) unchanged. Every call therefore raises \(F\) by at most one, proving the lower bound.

For the matching plan, read the binary digits from most significant to least significant. Execute \(S\) for the leading 1. For every remaining bit execute \(D\), followed by \(S\) exactly when that bit is 1. The invariant is that the native value equals the already read binary prefix. The plan uses one call per 1-bit and one doubling per non-leading bit, attaining (11). \(\square\)

For \(n=19=10011_2\), the reader issues
\[
S,D,D,D,S,D,S
\]
and receives the native states
\[
0,1,2,4,8,9,18,19.
\]
Seven actuator calls replace nineteen. Figure 2 draws the complete ladder. The proof applies to every positive \(n\), including requests not used when deriving the plan.

![Figure 2: the seven-call construction of 19](Q172-figure-2-constructor.png)

### 6.2 A constructor implemented by expansion changes the answer

Suppose \(D\) at native value \(n\) executes \(n\) unit increments instead. Then every native action is \(S\). Every completed execution from 0 to \(N\) performs exactly \(N\) increments. The compact construction expression can reduce source size, but it provides no actuator-call saving.

If native doubling has cost \(c_D(n)\) and increment has cost \(c_S(n)\), the finite positive-cost optimum is instead
\[
d(0)=0,\qquad
d(n)=\min\left(
d(n-1)+c_S(n-1),\
d(n/2)+c_D(n/2)\text{ when \(n>0\) is even}
\right). \tag{12}
\]
The final action reaching \(n\) must be one of these two possibilities. Both actions are nondecreasing on \(\mathbb N\), so an execution cannot overshoot \(n\) and later return to it. Thus induction proves the recurrence. An idle \(D(0)\) can be discarded.

The decisive evidence is whether the facility has a bulk double action and its measured cost law, not the presence of the written symbol \(D\).

### 6.3 Full per-instance costs

For a binary request of length \(\ell\), loading reads \(\ell\) bits. The plan writes and later reads \(F(n)\le2\ell-1\) action labels. Request decoding and native arithmetic are charged separately from actuator calls; increment and doubling are not claimed to be constant-time integer operations on an unbounded CPU.

For an explicit unary request, loading reads \(n\) successor symbols before any conversion to binary. Native actuation can still be reduced, but loading remains linear in that input's length. Producing every intermediate native value in full binary uses at most \(F(n)(\ell+1)\) displayed bits, so a fully annotated ladder can be quadratic in \(\ell\). An action-only ladder has \(F(n)\) labels.

A physical claim that one doubling has input-independent time, energy or material cost requires corresponding evidence. Equation (11) proves a count of certified actuator invocations only.

The replay harness receives an already decoded JSON integer. It reports the corresponding binary target, its length, plan symbols and annotated state-label widths. JSON serialization is a transport for the test input; it is not a measured unary or binary native loader. The native loading costs above are explicit model costs, and the Python harness makes no unit-cost claim for its integer arithmetic or formatting.

## 7. Transfer II: a quotient forgets a production witness

Let a native witness be \((a,b)\in\mathbb N^2\). Define
\[
(a,b)\sim(a',b')\iff a-b=a'-b',
\]
so the quotient is \(\mathbb Z\), with semantic map
\[
\sigma(a,b)=z=a-b.
\]

A native counter starts at zero and admits \(+\) and \(-\), each changing the counter by one and costing one actuator call. A witness facility exposes the cumulative counts \(a,b\). A quotient facility exposes only \(z\). Neither interface is assumed to expose action order.

This change identifies distinct production witnesses. It neither adds a constructor nor creates a shortcut action.

### 7.1 The same rule derives a historical audit

Inspection of a semantic fiber finds:

| Witness \((a,b)\) | Net value \(z\) | Actual calls \(a+b\) |
|---|---:|---:|
| \((0,2)\) | \(-2\) | 2 |
| \((4,6)\) | \(-2\) | 10 |

Thus the work used in producing a value is a consequential fact that the quotient does not determine. From the witness counters the rule derives
\[
c=\min(a,b),\qquad a+b=|z|+2c. \tag{13}
\]
The generated activity is **audit the work spent on canceling positive and negative increments**.

The witness reader inspects both counters and computes \(z,c\). The quotient reader cannot determine \(c\): the two rows above are an equal-observation, unequal-answer certificate from Theorem 1.

For \((a,b)=(8,5)\), the result is \(z=3,c=5\), with 13 actual calls. The figure pairs five positive units with five negative units and leaves three positive units unpaired. Figure 3 draws this pairing. These are count pairings, not a claim that the paired actions were consecutive or causally coupled.

![Figure 3: the retained cancellation count recovers the witness](Q172-figure-3-quotient.png)

If the semantic requirement permits any intermediate counter values and no other side effects or mandatory actions, three positive calls realize the same effect from zero. At least \(|z|\) calls are necessary because each changes the counter by at most one; the direct plan attains it. The generated future-work offer saves \(2c=10\) calls.

If intermediate states, order, mandatory transactions or other side effects matter, endpoint equality is insufficient for this replacement. The historical audit remains valid; the shortcut offer must then be rechecked against the stronger effect.

### 7.2 Exact minimal retained evidence

From \(z\) and \(c\), recover the original counters by
\[
a=\max(z,0)+c,\qquad b=\max(-z,0)+c. \tag{14}
\]

For fixed \(z\), distinct \(c\) give distinct witnesses and different exact work. Any extra evidence permitting reconstruction of the witness or exact call count must distinguish every such \(c\). Conversely, retaining \(c\) suffices by (13)–(14).

This is the coarsest sufficient information **relative to the already available \(z\)**, up to recoding separately in each \(z\)-fiber. It is not a claim that every physical encoding of \(c\) has the same read/write cost.

With a run-length bound \(H\), a feasible final value \(z\) admits exactly
\[
K_z=\left\lfloor\frac{H-|z|}{2}\right\rfloor+1 \tag{15}
\]
possible values of \(c\): all integers from 0 through the displayed upper bound. All are realized by \(a=\max(z,0)+c,b=\max(-z,0)+c\). A fixed-width additional record therefore requires at least \(\lceil\log_2K_z\rceil\) bits conditional on that \(z\), and indexing those values attains the bound.

Without a bound on \(H\), no uniform finite number of retained states suffices for exact \(c\). For the weaker question “did any cancellation happen?”, the single bit \([c>0]\) suffices. A full action history also suffices, but stores order information that these activities do not need.

Here \(H\) is an upper bound, not an observed exact call count. If a trusted total-call counter already gives the actual length \(T\), then \(c=(T-|z|)/2\), so no additional cancellation recorder is needed. Conditional on \(z\), \(T\) and \(c\) are equivalent evidence. Knowing the per-action cost law does not itself grant access to the realized \(T\).

### 7.3 Native online preservation and readback

Start with \((z,c)=(0,0)\). On a positive action increment \(c\) exactly when the previous \(z<0\), then increment \(z\). On a negative action increment \(c\) exactly when the previous \(z>0\), then decrement \(z\).

An algebraic implementation is:

~~~haskell
data Action = Plus | Minus

step :: (Integer, Integer) -> Action -> (Integer, Integer)
step (z, c) Plus  = (z + 1, c + (if z < 0 then 1 else 0))
step (z, c) Minus = (z - 1, c + (if z > 0 then 1 else 0))

readWitness :: (Integer, Integer) -> (Integer, Integer)
readWitness (z, c) = (max z 0 + c, max (-z) 0 + c)
~~~

**Proof of the invariant.** A positive action changes \((a,b)\) to \((a+1,b)\). Its minimum increases exactly when \(a<b\), equivalently \(z<0\). The negative case is symmetric. Induction proves \(z=a-b,c=\min(a,b)\) after every native prefix, and (14) proves readback. \(\square\)

With binary counters, the integer comparisons and increments have their actual bit costs; there is at most one \(c\)-increment per event. Retained state has \(O(\log(H+1))\) bits under a known horizon, while a literal \(H\)-event binary history has \(H\) action bits before indexing and framing. Preserving \(c\) needs access at the action boundary or to the old witness counters. It cannot be installed retroactively on a quotient-only past record.

The executable supplies a compact iterator fold for this recorder and a separate diagnostic mode. The latter preserves the input word and every intermediate \((z,c)\) record, costing \(O(H\log(H+2))\) diagnostic bits. That optional full trace is charged and is not used to justify the compact-state bound. The final native summary reader accepts only \((z,c)\), without access to the source action word.

The statistic does not recover action order. The histories \(+-\) and \(-+\) both yield \((z,c)=(0,1)\). This is an exact residual limitation, not an unfinished reconstruction.

## 8. What survives a change of presentation

Theorem 2 gives the exact answer for informational activities:

> A semantic activity survives the selected presentations and access rights precisely when its answer factors through their generated common quotient and has a feasible, costed native reader in each.

For a native fact such as the last executed instruction or a production witness, semantic descent can fail even when a local reader exists. Its activity can still be warranted locally. It must not be presented as an invariant of the final semantic value.

For a work offer, preservation additionally requires legal simulations of the actual native procedures, their relevant behavior and their resource ledger. Denotational equality by itself does not preserve optimal execution cost.

The same generation rule therefore gives different consequences:

| Change | Derived common activity | Derived local activity or obstruction | Figure/readback |
|---|---|---|---|
| \(J\) expands versus executes natively | Recover initial phase from final phase and certified trace effect | Genuine last-action distinction and call shortcuts; no recovery of erased source spelling after expansion | Five-cycle with native paths; equation (10) |
| Add \(D\) to unary construction syntax | Identify the denoted requested value through the stated evaluator | Fewer actuator calls only with an actual suitably costed bulk double | Action ladder and prefix invariant |
| Quotient \((a,b)\) by equal difference | Recover the same net value \(z\) | Historical cancellation count needs witness access or retained \(c\) | Paired count rows and equation (14) |

The common activities need not have identical drawings or identical costs. The evidence identifies their semantic answers; the native readers establish that each offered activity is executable.

**Invariance and its boundary.** Replacing semantic coordinates by a bijection \(\phi:S\to S'\) sends every generator of \(E\) to the corresponding generator of \(E'\). It therefore induces the bijection \([s]_E\mapsto[\phi(s)]_{E'}\), commuting with every native readback. More generally, if bidirectional simulations preserve the entire permitted observation/action interface, the promised effects, costs and program bounds, they transport every candidate program; applying this in both directions preserves the whole generated offer set up to semantic identification. With simulation overhead, only the corresponding directional cost bounds follow. These are claims about all admitted candidates, not a supplied identification of one favored task. Neither conclusion applies to a compiler that erases a witness or changes physical costs.

## 9. Why no unconditional universal selector exists

The earlier equal-observation and equal-evidence certificates already disprove selection from source equations and endpoint tables alone. Preference ambiguity persists even when the entire implementation is known.

There is also an algorithmic obstruction for unrestricted native programs. Given any machine \(M\), let the native input be one hidden bit \(x\in\{0,1\}\), with no initial observation. Provide a single informative access instruction that first simulates \(M\) on its fixed input and, if that computation halts, returns \(x\). Other permitted instructions return only a constant.

A terminating, exact, nonconstant information-recovery activity exists if and only if \(M\) halts. If \(M\) halts, invoke the reader. If it does not, every terminating allowed observation sequence receives only constant outcomes and cannot distinguish the two inputs. A complete terminating activity-existence solver would therefore decide halting.

For completeness, the halting obstruction follows by diagonalization: if a total program \(H(p,x)\) decided whether program \(p\) halts on \(x\), define \(D(p)\) to loop exactly when \(H(p,p)\) says “halts,” and otherwise halt. Running \(D\) on its own code contradicts either answer from \(H\).

The construction charges the simulation; it does not call that computation free. It concerns existence of a terminating exact reader, not an unearned time bound. A finite execution bound, decidable program class, or sufficient correctness/termination certificate supplies an appropriate scope for positive synthesis.

These impossibility results close the unrestricted variants. They are not reasons to leave the finite brief undecided.

## 10. Comparison with the strongest applicable baselines

The linked project results have specific scopes. [Q119 at the cited commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q119.md) synthesizes displays for specified finite task systems and accounts for simulations of the original accesses. [Q167 at that commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q167.md) derives summaries and realizations after adopting a particular summary objective; its prime-cycle example distinguishes that objective from route planning.

| Baseline | Conditions where it suffices | Exact boundary here |
|---|---|---|
| Definitional equivalence, including definable new notation or sorts where justified | The required claims are in the preserved semantic language. An enriched equivalence also suffices operationally if it preserves actual access, event boundaries and costs. | Eliminating a symbol preserves its denotation, not an unspecified implementation's call count or recorder. |
| Transport or synthesis of a fixed task, as in Q119 | The brief already supplies queries, edits, accepted answers and a resource contract; all used native accesses have costed simulations. | That task identification is an input. §§2–3 derive candidate answer partitions and effect comparisons before invoking any fixed-task display method. |
| Exact costing of original and alternative native procedures | A work interest is adopted and the feasible alternatives are complete within the scope. All-pairs shortest paths fully settle the five-cycle routing control. | It does not rank information recovery against reducing calls. Incomplete alternatives establish an improvement, not an optimum. |
| Retain complete histories | Recording starts before the desired distinction is erased; the log is accessible; its storage and readback costs are acceptable. | Full post-expansion histories still erase \(J\) versus \(AA\). Full accessible histories can be sufficient, but do not determine which question deserves priority. |

For the logical baseline, the unique-model-expansion and formula-translation properties of definitional extensions are stated in Barrett and Halvorson, *Morita Equivalence*, §3, Theorems 3.1–3.3. Their extension to definable sorts is treated in §4. These are semantic results; operational premises would have to be specified in the signature or separately certified. [Primary source](https://arxiv.org/html/1506.04675v1).

No novelty claim about partition refinement, finite exhaustive synthesis, shortest paths or minimal sufficient information is needed. Their combined role here is to derive an activity after receiving native access evidence, and to expose exactly which absent fact or preference prevents a recommendation.

## 11. Application procedure and closure

For an actual brief:

1. State the semantic situations and every behavior that an execution substitution must preserve.
2. List the reader's actual native inspections, actuators and recording boundaries. Distinguish designer knowledge from reader access.
3. State the adopted broad interests and resource budgets. Do not silently turn symbol count into native cost.
4. Generate observable partitions and equal-effect procedure comparisons. Derive the common semantic quotient from the separate facilities.
5. For each offer, give a native acquisition/readback procedure, an operational figure and the complete cost condition.
6. If compatible implementations disagree, compute a separating clarification or certify that the feasible tests cannot separate them.
7. Return incomparable warranted offers when the remaining choice is a user preference.
8. Replay the native reader on an instance produced after the reader is fixed, and retain the input and output for inspection.

The necessary choices left to the user are now precise: which broad interests matter; which side effects and intermediate constraints must be preserved; resource weights or budgets; and the expected reuse count where setup costs matter. None is inferred from a mere change of notation.

The executable accompanying this report implements the common-quotient calculation, exact factorization checks, the three native readers, finite checks of the formulas, and the clarification examples. It does not claim to implement the full arbitrary bounded-program/figure enumeration of Theorem 3. The theorem proves that scope; the executable checks the general partition construction and these case studies. The separate verification and fresh-replay files state the exact executed coverage.

All requested alternatives are therefore resolved within their warranted scope: constructive offers where the evidence suffices; a concrete observation collision where it does not; a coarsest answer where “weakest evidence” is well-defined; a counterexample where it is not; and explicit undecidability and preference obstructions for the unrestricted demand.

## 12. Executed verification and new native instances

The final verifier passed **79,047 assertions**. Their executed domains are:

| Check | Executed domain |
|---|---|
| Common semantic quotient | Equivalence closure of local ambiguities; all 16 Boolean semantic answers on a four-state example |
| Exact readback | Valid factorizations and explicit rejected identity, spelling and cancellation readers |
| Five-cycle recovery | All 63 source words of length at most five, all five starts, both implementations: 630 native runs |
| Five-cycle optimum | All 25 start/target pairs per implementation |
| Successor/doubling optimum | Dynamic programming versus (11) for every target from 0 through 4,096 |
| Constructor expansion | Explicit unary strings through \(2^{16}\) successors |
| Quotient recorder | All 2,047 positive/negative action words of length at most ten |
| Minimal additional evidence | Every feasible net value for upper bounds 0 through 20 |
| Clarification | Exact-profile quotient and the counterexample to a least sufficient question for arbitrary acceptable selection |
| Operational ledger | Compact/diagnostic reader agreement and explicit local-pass/output counts |

These are finite executable checks. The displayed proofs establish the unbounded formulas; the checks do not replace them.

The final reader was frozen at SHA-256

~~~
634ebd6cc4d177b4180c0eb2f1dee8654ecaf3d1d82ab5a80a22454d7540c3f7
~~~

Only then were new inputs generated, with seed

~~~
1224a258c55bb6a8306d45596b6ae018
~~~

The fixture uses 17-symbol cycle commands, a target larger than 4,096, and a 29-action quotient run. These are outside the verifier's respective instance ranges. The initial phase and reference witness counts are retained in a separate manifest and are not supplied to the deployed recovery functions.

| New native instance | Observed/retained evidence | Reader result and use cost |
|---|---|---|
| Cycle source AJJJJAJJJJJJJJJAJ, expansion | 31 native \(A\) events; endpoint 3 | Displacement 1; start 2; last native action \(A\); 31 event reads |
| Same source, genuine actions | The 17 recorded \(A/J\) events; endpoint 3 | Same start 2; last native action \(J\); 17 event reads |
| Swap the final \(AJ\) to \(JA\) | Same endpoint and displacement in both implementations | The genuine last action changes to \(A\); the expansion record remains 31 \(A\)'s |
| Requested value 8,409 | A decoded target; binary digit sequence for the bulk planner | 19 genuine calls, versus 8,409 unary or macro-expanded calls |
| 29 positive/negative actions | Installed recorder's final \((z,c)=(1,14)\) | Recovers \((a,b)=(15,14)\), exact past work 29, and direct future minimum 1 when only the endpoint matters |

There are eight replay records: four cycle records, three counter facilities and one quotient record. All eight agree with their separate reference answers. The complete event sequences, counters, native action segments, diagnostic pass counts and output widths are in the supplied JSON evidence.

Run from the extracted package directory:

~~~bash
python3 q172_check.py --verify
python3 q172_check.py --replay q172_fresh_inputs.json
python3 q172_fresh.py --seed 1224a258c55bb6a8306d45596b6ae018
~~~

The first two commands require only Python's standard library. The third regenerates the recorded fresh fixture after checking the frozen reader hash. The PNG/SVG figures are already included; regenerating them with q172_figures.py additionally uses Pillow.
