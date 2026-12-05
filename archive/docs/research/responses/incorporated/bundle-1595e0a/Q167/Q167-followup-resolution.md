# Q167 follow-up resolution: derive a lost native question, then build jointly or ask

## 1. The result

The missing decision can be resolved conditionally, with an exact boundary on what the subject alone determines.

The procedure below accepts finite native operation tables. It adds one general interface: construct finite call trees from those operations, record their syntax, execute them, and inspect a recorded node. It derives two kinds of offer:

1. Produce a native construction with the same final-value function using the fewest native calls, when a strict saving exists.
2. Recover a **generated native field of the original construction** that its final-value function does not determine.

The second offer is not supplied as “routes,” “last command,” “root,” or “left argument.” The procedure generates all admitted node-path inspections, tests which fail to factor through the final-value function, and retains every cheapest failed inspection. Changing the native law can change the selected field.

It then computes the exact amount of record-dependent information needed for each combination of guarantees. If all generated guarantees fit, it builds a joint figure. If they do not, it exposes the feasible alternatives before a fresh record is encoded. The reader's answer selects a materially different figure and decoder.

For the two principal inputs, with at most three native calls and three retained bits:

| Native subject | Admitted records | Final-value functions | Generated field | Messages for construction | Messages for field | Messages for both | Decision |
| --- | ---: | ---: | --- | ---: | ---: | ---: | --- |
| Five-cycle with advance and two-position jump | 15 | 5 | Original root label | 5 | 3 | 11 | Ask which guarantee to retain |
| Binary union on the four subsets of `{u,v}` | 102 | 3 | Original root label | 3 | 3 | 5 | Build one joint figure |

Eight messages are available. These different decisions follow from the native tables under the same rule. Sections 5–8 prove the claims; §12 gives source-level replay.

This is not a claim to infer an unrestricted human purpose from an algebra. The added interests in avoiding native work, exposing lost native evidence, and preferring inexpensive inspections are explicit. The identifiability theorem in §6 shows exactly when an additional purpose choice is necessary, and how little clarification suffices within a specified set of contracts.

## 2. What is supplied, and what the method adds

### 2.1 Native input

An accepted subject is a finite, nonempty, single-sorted algebra

\[
\mathcal A=(A,(f_\sigma:A^{a_\sigma}\to A)_{\sigma\in\Sigma}).
\]

The JSON input supplies distinct labels for the values, distinct human-readable operation labels, each operation's arity, and its complete table. The engine uses operation indices as symbol identities. It does not interpret the labels. Nullary operations are permitted. A value label is **not** permission to set an input to that value by a free native command.

The principal subjects are independently specified: a permutation action on five positions, and a binary operation on subsets. The same compiler also accepts noninjective unary comparators, other binary laws, a ternary operation with a native constant, and an empty operation signature.

An axiomatization or infinite family can be used only after a finite model, effective finite restriction, or finite instance has been supplied and its native tables justified. Obtaining that model and those tables is additional work. No theorem here claims completeness for arbitrary infinite theories.

The source does **not** supply a task, purpose list, desired witness, diagram, preferred inspection path, scoring weights, or a mapping from native features to activities.

### 2.2 Uniform construction and inspection access

Let

\[
p=\max(1,\max_{\sigma\in\Sigma}a_\sigma),
\]

taking the maximum native arity to be zero for an empty signature. The general interface provides \(p\) input ports and the free call-tree language

\[
t ::= \operatorname{Input}(i)
\quad\mid\quad
\operatorname{Apply}(\sigma,t_1,\ldots,t_{a_\sigma}),
\qquad 1\le i\le p.
\]

This grammar is generated from native arities. It is identical across subjects. The choice of \(p\) is a declared convention, not an inferred reader preference.

Each application costs one native call:

\[
c(\operatorname{Input}(i))=0,\qquad
c(\operatorname{Apply}(\sigma,\vec t))=1+\sum_j c(t_j).
\]

A repeated child reference executes its tree again. The mathematical execution model is a tree, even when the compiler stores child indices and reuses already computed function vectors. Let-binding, runtime reuse, arbitrary circuits, and unlisted primitives are outside this cost claim.

The interface records a construction as it is made. It permits reading the native operation symbol or input-port reference at a child path, returning `Missing` if that path is absent. Such access is an explicit addition to an extensional operation table. A table of final values does not imply that a past construction was recorded.

Thus the new evidence concerns an actual recorded construction, or a construction a person makes during the proposed encounter. It is not an intrinsic property of its resulting value. Two different records can denote the same function. Capturing syntax alone does not establish that its operations were physically performed; the supplied interface separately executes native recipes on chosen inputs.

### 2.3 Ordinary limits and the retained-message contract

The procedure receives a native-call bound \(L\ge0\) and a retained register width \(b\ge0\). Let

\[
T_L=\{t:c(t)\le L\}.
\]

The record is available to the encoder. Afterwards the decoder receives one of at most \(2^b\) record-dependent messages. It also has public tables fixed by the subject and the chosen design. The original record, its catalogue index, previous choices about that record, and other record-dependent data are unavailable.

The bits constrain the variable code, not the pixels occupied by the public legend or the JavaScript heap. A highlighted public row is one way to display the code. Its native decoder can draw a call tree or print a retained field. Those drawings are functions of the code and public data; they cannot supply additional facts about the discarded record.

The encoder, compiler, public tables, output drawings, and native execution are all charged separately in §10. If the original record remains available, the reader can inspect it directly and the retention lower bound does not apply.

### 2.4 Declared choice principles

The method introduces these general interests:

- **Equivalent final calculation with fewer native calls.** Offer minimum construction only if at least one admitted record can be shortened.
- **Available native evidence that an effect view erases.** Offer the least expensive lawful node inspection whose answer is not determined by the complete final-value function.
- **Joint guarantees when affordable.** Use exact attained-answer profiles to preserve all generated guarantees when possible; otherwise expose the feasible frontier.
- **No semantic preference between ties.** Retain every minimum construction, every cheapest lost inspection, and every minimum witness pair. A display may order them for navigation.

These are human choice principles built into the method. Nothing proves that a reader values them. In particular, the preference for cheaper inspections is explicit. There are no cross-purpose utility weights, and no rule saying “a cycle means routes” or “a semilattice means explanation.”

## 3. The compiler and its derived questions

### 3.1 Compile complete final-value functions

For each admitted tree, compute

\[
E(t):A^p\longrightarrow A
\]

by executing it on every assignment to its input ports. This is the complete **final-value function**, not every fact about native execution.

Partition \(T_L\) by equality of \(E\). For each attained function \(e\), retain

\[
\mu(e)=\min_{E(t)=e}c(t),
\qquad
\operatorname{Opt}(e)=\{t:E(t)=e,\ c(t)=\mu(e)\}.
\]

The construction capability \(C\) promises to return a member of \(\operatorname{Opt}(E(t))\) for any captured record \(t\). It is offered only when some \(c(t)>\mu(E(t))\).

This optimum is global within the stated free-tree calculus for every effect attained within \(L\): any strictly cheaper tree would itself have cost at most \(L\), and therefore would have been enumerated. It is not a lower bound on unrestricted computation or on programs with stored intermediate results.

Equality of \(E\) also justifies replacement in any larger native call-tree context: equal input functions give equal arguments to the parent operation, and induction to the root gives the same final value. This is the precise calculation guarantee; it does not assert equality of original record fields.

### 3.2 Generate lawful native inspections

Let \(r=\max_\sigma a_\sigma\), taking \(r=0\) for an empty signature. Enumerate every child path \(w\) of length at most \(L\), with child indices in \(\{0,\ldots,r-1\}\). The root is the empty path.

For each path, define \(O_w(t)\) to be the operation symbol, input-port reference, or `Missing` at that path. Its declared inspection budget is \(|w|+1\) node/child probes. The implementation also records the actual probes, including early missing-path termination.

Test

\[
E(t)=E(u)\Longrightarrow O_w(t)=O_w(u).
\]

If this holds, \(O_w\) factors through \(E\). If it fails, the field distinguishes native records that even the full final-value function identifies.

Select every failed inspection of minimum declared cost. Exact duplicate answer functions may be merged while retaining all their paths. Select minimum witness pairs by the lexicographic rank

\[
\bigl(\max(c(t),c(u)),\ c(t)+c(u)\bigr),
\]

retaining all ties. Each witness has equal complete final-value functions and different native field answers. The selected witnesses receive native step traces on every input assignment. All other failed inspections retain their complete answer tables and all minimum witness pairs.

The root and the child positions are candidates because they are lawful fields of every construction record. Whether any of them becomes an offer is determined by the factorization test. Section 9 changes the native law and obtains different selected fields.

### 3.3 Compute designs, rather than merely list questions

For each generated capability bundle \(F\), form its attained answer profiles

\[
P_F=\{(f(t))_{f\in F}:t\in T_L\},
\qquad m(F)=|P_F|.
\]

For \(C\), use the final-function class as its answer coordinate; its public decoder returns all corresponding minimum trees. For an inspection, use the actual native field answer.

Assign one message to each attained profile and produce the complete record-to-message classifier and native decoders. Only attained tuples count; multiplying the individual answer counts would overcharge impossible combinations.

The decision is:

1. No strict saving and no lost inspection: return the native baseline with that certificate.
2. The bundle of all generated capabilities fits: build its profile figure.
3. Some nonempty bundle fits, but the full bundle does not: show every maximal feasible bundle and ask which guarantee to retain, or whether to increase the budget.
4. No nonempty bundle fits: report the exact resource obstruction and each threshold.

A “clarify” result can have only one nonempty feasible bundle. Then the choice is to accept that available guarantee, increase resources, or decline it. It does not imply that two affordable figures exist.

The method chooses a minimum message alphabet for the stated guarantees. It does not prove a uniquely best visual style. The supplied renderer is one generic implementation: a public profile legend, a selected message, native call-tree output, and labelled original-field output.

## 4. Why the evidence rule transfers

**Theorem 1 — completeness of the native-field audit.** For the admitted trees,

\[
E\text{ is injective on }T_L
\quad\Longleftrightarrow\quad
\text{every generated }O_w\text{ factors through }E
\quad\Longleftrightarrow\quad
\text{the audit finds no lost inspection}.
\]

**Proof.** If \(E\) is injective, every function of a record factors through its \(E\)-class. Conversely, the node-path inspections separate distinct trees. Unequal roots have different operation or input labels. If the roots agree, unequal trees have unequal children at some argument position; repeat this comparison until a native label or path-presence difference is reached. A tree of cost at most \(L\) has no node deeper than \(L\), so an enumerated path detects the difference. Thus equal answers to every \(O_w\) imply identical trees. If all inspections factor through \(E\), equality of \(E\) forces all those answers equal, hence forces identical trees. The last equivalence is the exhaustive factorization test. ∎

**Corollary.** A strict native-call saving implies a lost native inspection. The original tree and a cheaper equivalent tree are distinct records with equal \(E\).

The converse is false: two equal-cost trees can have equal \(E\) and different native fields. Addition modulo five in §9 supplies such a case with no strict savings anywhere in the admitted language.

This theorem applies uniformly to unary, binary, ternary, nullary, and mixed finite signatures. It is not an inference from a few chosen diagrams.

**Renaming invariance.** A bijection of native values and a consistent renaming of operation symbols transport trees, input assignments, native evaluations, inspection answers, witnesses, and attained profiles. Equality of functions, call costs, inspection costs, and message counts are preserved. Keeping all ties prevents label spelling or enumeration order from becoming a purpose-selection rule. The checker tests a native-value permutation and operation-label renaming for every supplied case.

## 5. Exact information needed for a figure

**Theorem 2 — attained profiles are the exact minimum message alphabet.** A deterministic retained-message encoding admits exact decoders for every guarantee in \(F\) if and only if its message partition refines the attained-profile partition. Therefore it requires at least \(m(F)\) messages, and the compiled profile design attains that bound.

**Proof.** If two records receive the same message, the decoder has the same public data and must give the same required answers. Records with different required answer tuples cannot receive the same message. Hence at least one message per attained tuple is necessary. Conversely, encode the tuple's profile number and use its public decoder. This supplies every required answer. ∎

For construction, allowing any minimum tree does not weaken the lower bound: \(\operatorname{Opt}(e)\) and \(\operatorname{Opt}(e')\) are disjoint when \(e\ne e'\), because one tree denotes only one function. The decoder must distinguish those functions to return a correct native tree.

The exact fixed-width threshold is

\[
b(F)=\lceil\log_2m(F)\rceil.
\]

Neither an alternative arrangement of pixels nor a symbolic decoder can beat this bound under the same retained-message contract. Random guessing does not satisfy the exact guarantees.

**Purpose-independent alternative.** Retaining enough information to answer every lawful record-field question requires and suffices with \(|T_L|\) messages. Necessity follows because the fields separate every pair of records; sufficiency follows by storing the record identity and using the public record table. Thus \(\lceil\log_2|T_L|\rceil\) bits remove this information obstruction, although construction and reading costs still remain.

This alternative matters: at four bits the cycle can retain all fifteen records, not just the eleven joint profiles. A designer must not call the eleven-profile view uniquely preferable at that register width. The full-record view preserves more native evidence, with a larger public table and different reading work.

## 6. What the weakest useful clarification says

Let \(U\) be the admitted intended contracts and \(\mathcal D_u\) the feasible designs satisfying contract \(u\).

**Theorem 3 — clarification criterion.** A subject-only design works for every admitted intention exactly when

\[
\bigcap_{u\in U}\mathcal D_u\ne\varnothing.
\]

A clarification \(q:U\to Q\) restores such a choice exactly when, for every attainable answer \(a\),

\[
\bigcap_{u:q(u)=a}\mathcal D_u\ne\varnothing.
\]

**Proof.** Before clarification the same design must satisfy every possible contract. After an answer it must satisfy every contract still compatible with that answer. Nonempty intersection is precisely the existence of such a design in either case. ∎

For two contracts, \(C\) and an original-record inspection \(O\), suppose

\[
|\operatorname{im}E|,\ |\operatorname{im}O|
\le 2^b
<|\operatorname{im}(E,O)|.
\]

Each contract is individually affordable; no design satisfies both. Consider two worlds with the same native subject, the same bounds, the same complete operation tables, and the same available record language. In one world the required future guarantee is \(C\); in the other it is \(O\). Every observation of the subject is identical. Their appropriate designs differ, and their feasible design sets have empty intersection by Theorem 2.

No additional subject-only observation can distinguish these worlds. Under the promise that the reader requires one of these two guarantees, one binary answer is necessary and sufficient:

> After a fresh construction is recorded and then discarded, which guarantee should this figure retain: a minimum-call construction with the same final function, or the generated field of the original construction?

The interface first demonstrates the difference on a minimum native witness. It then asks for this **future guarantee**, before the fresh record is chosen or captured. Agreement about one illustrative pair is not treated as evidence of a general human preference.

“Both” requests the computed larger capacity. “Neither” declines the generated offers. An arbitrary third purpose requires a new contract. These answers enlarge the choice space; one bit is not claimed to identify unrestricted human aims.

This supplies indistinguishable starting information, materially different appropriate designs, and an exact minimal clarification within a stated two-contract scope. It does more than observe that preferences differ.

## 7. Principal input I: the five-cycle

Let \(A=\mathbb Z/5\mathbb Z\), with

\[
\operatorname{advance}(x)=x+1,\qquad
\operatorname{jump}(x)=x+2.
\]

There are no nullary operations. Write \(A\) and \(J\) for these commands and write words in execution order, so \(JAA\) means \(A(A(J(x)))\). A unary tree's root is its **last** command.

### 7.1 Why the familiar summary interest is empty

A congruence preserved by advance is invariant under every power of advance, including its inverse. If it relates distinct positions \(i,j\), translation invariance relates \(0\) to \(j-i\). Every nonzero residue generates the additive group of order five, so all five positions are equivalent. Otherwise the congruence is equality.

Thus only equality and the universal relation exist. The additional jump is \(A^2\), so it introduces no further constraint and creates no proper nonconstant quotient. The previous interest in a smaller nonconstant calculation summary therefore offers nothing on either signature.

### 7.2 What the new rule derives

At \(L=3\), the two-command language has

\[
1+2+4+8=15
\]

records and five final functions, one for each displacement. The shortest root-loss witness is

\[
AA=J\quad\text{as functions},
\]

with costs two and one, and original roots \(A\) and \(J\). This derives the question about the original last command from the general node-path audit.

Nine records admit a strict saving: \(AA\) and all eight three-call words. The construction classes require five messages. The root answers are input reference, advance, and jump, requiring three messages.

For displacement zero, all three root answers occur: the empty word, a three-call word ending in advance, and one ending in jump. For each nonzero displacement, both operation roots occur. Hence

\[
m(C,O_{\varnothing})=3+4\cdot2=11.
\]

At three retained bits, five messages and three messages fit separately, but eleven do not. This is the two-world obstruction of §6.

The actual alternatives are:

| Answer before capture | Figure built | Guaranteed native result | Evidence unavailable from that code |
| --- | --- | --- | --- |
| Preserve equivalent construction | Five-row function legend, code, and minimum call tree | An executable minimum-call construction for every future input | The original last command |
| Preserve original recorded field | Three-row native-label legend and code | Input reference, advance, or jump at the original root | The original final function and its minimum construction |
| Preserve both | Eleven-profile legend, requiring four bits | Both answers, separately labelled | Other details of the original record |
| Preserve the full record | Fifteen-record legend, also requiring four bits | Exact original tree and all its fields | No record information; public and reading costs are larger |

### 7.3 Fresh encounter after the choice

Capture the fresh record \(JAA\), then discard it. From fresh state \(3\), its native execution is

\[
JAA:\quad3\to0\to1\to2.
\]

The construction figure decodes the unique minimum recipe \(JJ\):

\[
JJ:\quad3\to0\to2.
\]

It supplies a native action with one fewer call, correct on all five starting states. Its last command is jump. The original recorded construction's last command was advance.

The inspection figure instead returns **advance**, a fact about the original recorded tree. It cannot infer the minimum equivalent recipe: \(A\) and \(JAA\) have the same original root but different final functions, whose minima are \(A\) and \(JJ\).

Conversely, \(AAJ\) and \(JAA\) have the same final function and the same minimum recipe \(JJ\), but different original roots. This gives direct evidence of what the construction code loses.

The static fresh-record figure displays the original record for explanatory comparison. The interactive decoder clears it after capture and shows only what its chosen code supports.

### 7.4 Where this rationale disappears

Remove jump while keeping \(L=3\). The records

\[
\varepsilon,\ A,\ AA,\ AAA
\]

have four distinct final functions. There is no strict saving and every native field factors through \(E\). The procedure returns the native baseline; it does not invent another activity.

At \(L=5\), \(A^5=\varepsilon\) creates a saving and a lost root. There are six records, five effects, two root answers, and six joint profiles, so three bits support the joint figure. They also support full record retention.

With both commands, the five effects, three root answers, and eleven joint profiles remain unchanged for every \(L\ge3\), whereas the full record count is \(2^{L+1}-1\). Thus the joint/full-record cost difference is not limited to the three-call illustration.

## 8. Principal input II: binary union

Let

\[
A=\mathcal P(\{u,v\}),\qquad f(S,T)=S\cup T.
\]

The source supplies four native values and one binary table, with no constants. The common arity convention now generates two input ports \(x,y\).

### 8.1 Derived functions and joint capacity

Every admitted term denotes the union of the input ports referenced by its leaves. Therefore its function is exactly one of

\[
x,\quad y,\quad x\cup y.
\]

These are distinct functions on the sixteen assignments. Their minimum call costs are \(0,0,1\); the last class has both minimum trees \(\operatorname{union}(x,y)\) and \(\operatorname{union}(y,x)\).

Let \(\tau_c\) count trees with exactly \(c\) calls. Then

\[
\tau_0=2,\qquad
\tau_c=\sum_{i=0}^{c-1}\tau_i\tau_{c-1-i}.
\]

For \(c=0,1,2,3\), the counts are \(2,4,16,80\), so there are 102 records. Only the two input references and the two mixed one-call trees are minimum. The remaining 98 records admit strict savings.

The cheapest lost inspection is again the root, now with native answers input 1, input 2, and union. Witnesses include \(x\) versus \(\operatorname{union}(x,x)\), and the corresponding pair for \(y\).

Exactly five effect/root profiles are attained:

\[
(x,\operatorname{Input}1),\
(x,\operatorname{union}),\
(y,\operatorname{Input}2),\
(y,\operatorname{union}),\
(x\cup y,\operatorname{union}).
\]

Five fits within eight, so the same decision rule builds the joint figure without a purpose clarification. At two bits the two individual three-message capabilities fit and the five-message joint does not; the clarification becomes necessary.

### 8.2 Why multiple familiar offers still miss one capability

This algebra has three smallest proper nonconstant quotients, each of size two: test membership of \(u\), test membership of \(v\), or test nonemptiness. Each maps union to Boolean disjunction. Exhaustive native congruence checking finds five proper nonconstant quotients in total.

These are different calculation summaries, but every final-value summary misses the same original-record evidence. The trees \(x\) and \(\operatorname{union}(x,x)\) give the same full native value on every assignment, yet their roots differ. Any summary of their final native value also agrees. Supplying several such summaries does not recover the actual original root. A native realization chosen from a summary cannot identify which original tree was recorded.

The generated inspection therefore supplies a materially different purpose despite a nonempty collection of familiar summary offers.

### 8.3 Fresh encounter

After the joint figure is built, capture

\[
\operatorname{union}(y,\operatorname{union}(y,y)).
\]

Use fresh inputs \(x=\{u\}\), \(y=\{v\}\). Executing the original tree makes two native union calls and returns \(\{v\}\). The joint code supports two distinct answers:

1. Return the native input-port reference \(y\); it computes the same function with zero native calls.
2. Report that the original root was the native operation union.

The second answer is not read from the rewritten recipe, whose root is now input 2. The figure labels the original field and new recipe separately.

A construction-only code identifies \(y\), \(\operatorname{union}(y,y)\), and the fresh record, losing the original root distinction. A root-only code identifies every union-rooted tree, including ones denoting \(x\), \(y\), and \(x\cup y\), losing the guaranteed construction. Full identity recovery needs \(\lceil\log_2 102\rceil=7\) bits; the generated joint needs three.

The reasoning extends to \(\mathcal P(S)\) for every nonempty finite \(S\), with two input ports and \(L\ge1\): there are three final functions and five root/function profiles. The native table has \(4^{|S|}\) rows and all-assignment compilation grows accordingly. This is a family result, not an uncharged translation from arbitrary set theory.

## 9. Controls that change or remove the selected purpose

### 9.1 Change the law while keeping values, signature, and limits

On the same five labelled values, use one binary symbol `combine`, two ports, \(L=2\), and \(b=4\).

For maximum, there are 22 records, three final functions, 18 strict-saving records, and a lost root field. The joint construction/root design needs five messages.

Replace the table by addition modulo five. A term's function is

\[
(x,y)\mapsto a x+b y\pmod5,
\]

where \(a,b\) count its input references. Its leaf count is \(a+b=c(t)+1\in\{1,2,3\}\). These coefficient totals cannot agree modulo five across different admitted costs. Distinct coefficient pairs in this range denote distinct functions, as witnessed by the assignments \((1,0)\) and \((0,1)\).

Consequently there are nine functions and **no strict saving**. The construction-interest principle produces no offer.

The root is determined by \(E\): the two leaf projections are distinguishable from all nonleaf functions, and every nonleaf root has the one native symbol. But

\[
\operatorname{combine}(x,y)
\quad\text{and}\quad
\operatorname{combine}(y,x)
\]

have equal complete functions and different immediate-child input references.

The procedure therefore selects both child paths `[0]` and `[1]`, tied at inspection cost two. Their joint answers require nine messages and fit in four bits. The generated purpose is to recover how the original first and second arguments were supplied, at the level of their input/operation/missing labels.

For a fresh record \(\operatorname{combine}(y,x)\) and inputs \(x=1,y=2\), the final native value is \(3\). The joint inspection figure reports “first child: input 2; second child: input 1.” The swapped record returns the same value on this and every assignment but has different field answers. Root inspection would say only “combine” for both.

This control establishes that neither a work-saving offer nor the root question is built into the output.

### 9.2 Preserve savings while moving the selected field

Use the three values \(1,2,3\), one binary operation, and \(L=3\). For maximum, the root is the cheapest lost field.

Replace maximum by

\[
f(a,b)=\min(3,a+b).
\]

The six final functions are \(x,y,f(x,x),f(x,y),f(y,y)\), and the constant function \(3\). Every tree with at least two calls has at least three leaves, hence denotes \(3\). All 80 three-call trees shorten to two calls. The value label `3` is not a native nullary command.

The root factors through \(E\): a leaf projection can return \(1\), while every nonleaf returns at least \(2\). Both immediate-child fields fail to factor, so both become offers alongside construction.

With \(C\) for construction and \(P,Q\) for the two selected fields:

| Bundle | Exact messages |
| --- | ---: |
| \(C\) | 6 |
| \(P\) or \(Q\) | 4 |
| \(C,P\) or \(C,Q\) | 9 |
| \(P,Q\) | 10 |
| \(C,P,Q\) | 11 |

At three bits the three singleton guarantees are pairwise incompatible. The clarification has three alternatives, requiring at least two binary answers in the worst case. At four bits the joint figure fits. This prevents an unjustified universal claim that one bit always resolves purpose.

### 9.3 Another native structure

The replay also supplies six permutations of three entries with two adjacent compare-and-order operations. At \(L=3,b=3\), the compiler finds 15 records, six functions, eight strict-saving records, and seven joint construction/root profiles. It builds a joint figure.

These unary operations are noninjective, unlike cycle advance and jump. The result is verified from their native tables without a sorting-purpose adapter. The renderer's data use the permutation labels `012` through `210` and symbols `L,R`; the separate native input generator uses consistently renamed labels with the same tables.

## 10. Finding, drawing, and recovering are all charged

Let \(N=|A|\), \(T=|T_L|\), \(D=N^p\), \(r=\max a_\sigma\), and

\[
H=\sum_{d=0}^{L}r^d
\]

with \(H=1\) when \(r=0\). Let \(k\) be the number of generated capabilities after merging exact duplicate inspection functions.

### 10.1 Discovery and certificate costs

The implemented compiler performs:

- \(D(T-p)\) native table applications to compose every nonleaf function vector from previously compiled children; \(DT\) final-value entries are stored.
- \(HT\) inspection-answer and factorization rows, with at most \(HT(L+1)\) selector probes.
- At most \(H\binom T2\) same-effect witness-pair tests.
- \(2^kT\) record classifications across all capability bundles. Their tuples read \(k2^{k-1}T\) coordinates when \(k>0\).
- At most \(2^kT\) attained-profile rows across those bundles.

Tree generation, comparisons, dictionary construction, native record syntax, JSON serialization, and public decoder output also require work and storage. These counters are separate operation counts, not a claim that the whole compiler takes only the number of native table applications. No polynomial-time claim is made.

For each selected minimum witness pair \((t,u)\), full replay makes

\[
D(c(t)+c(u))
\]

native calls and reads every node of both unfolded trees on every assignment. Unselected minimum pairs remain certified by independently verified complete functions; omitting their duplicate step traces does not omit their equality or minimality checks.

The native-quotient comparator additionally enumerates every partition of \(A\) and checks compatibility with every native operation, with early rejection. Its costs are separately reported.

Actual final producer counts are:

| Charged work | Cycle \(A,J\) | Union | Saturated addition |
| --- | ---: | ---: | ---: |
| Native input table rows | 10 | 16 | 9 |
| Native records generated | 15 | 102 | 102 |
| Function-compilation native applications | 70 | 1,600 | 900 |
| Function-vector entries | 75 | 1,632 | 918 |
| Inspection selector probes | 145 | 4,606 | 4,606 |
| Factorization rows | 60 | 1,530 | 1,530 |
| Witness-pair tests | 68 | 53,370 | 63,854 |
| Selected-witness replay native calls | 15 | 32 | 36 |
| Selected-witness replay node reads | 25 | 128 | 108 |
| Classifier rows, all bundles | 60 | 408 | 816 |
| Profile rows, all bundles | 20 | 12 | 54 |
| Quotient-baseline partitions tested | 52 | 15 | 5 |
| Quotient-baseline native table rows checked | 192 | 169 | 32 |

“Profile rows, all bundles” includes the empty bundle and every alternative. It is not the size of the selected figure. The selected cycle figures have five or three messages; the union joint has five.

### 10.2 Per-record and per-encounter costs

Recording or parsing a native tree reads its nodes. If an external record is not already a catalogue entry, recognizing it also costs work; a direct exhaustive matcher takes at most \(T\) tree comparisons. The supplied interface presents the already compiled catalogue, so a selected entry has a direct classifier address. That encoder address is erased after capture.

Capturing then performs one classifier lookup. Decoder lookup returns a public row. Drawing a returned native tree requires visiting its nodes; presenting all tied minima requires the corresponding total output size. A field answer is a native symbol or port reference. Executing a returned recipe on fresh native inputs requires its counted native calls, plus input reads and presentation of the output.

At a fixed primitive-operation model, every tree with cost at most \(L\) has at most \(1+rL\) nodes, so these per-tree readings and drawings have an explicit finite bound. The root is one probe; the selected child inspection is at most two.

Saving one native call on one encounter does not repay the compilation work above. Repeated use can amortize compilation only under a workload with enough actual savings. No workload distribution, human reading speed, learning benefit, or preference probability has been assumed or measured.

## 11. Comparisons and the scope of the conclusion

| Comparator | What it provides | What the present rule adds or cannot claim |
| --- | --- | --- |
| Fixed catalogue of calculation summaries and native realizations | Proper operation-preserving quotients and ways to implement their calculations | Empty on the prime cycle; several union summaries still lose original-record evidence. The audit generates a native inspection and proves its retention cost. |
| An equally expressive programmable catalogue | Can include this compiler as one entry | No absolute separation is claimed. A universal catalogue can emulate the method. The substantive condition is absence of per-source activity selection or a feature-to-purpose dictionary. |
| Generic query enumeration | All admitted questions and answers | Used internally, then filtered by semantic loss and inspection cost; minimum witnesses, exact feasible bundles, decoders, and a concrete construction decision are produced. There is no claim to avoid finite enumeration. |
| Native depiction or full original record | All visible native syntax, assuming it remains available | Answers field questions directly. If retained across the boundary, its information must be charged. Full-record retention is explicitly offered when it fits. |
| Ordinary symbolic work | Can prove the same equalities, shorten terms, and retain syntax | The native proofs are not diagram-exclusive. A symbolic code has the same exact-message obstruction under the same access contract. Circuits with reuse may improve on the declared call-tree cost. |
| Directly ask for a task | Supplies a contract if the reader can already name it | Remains sufficient. Generated witnesses make the consequences concrete for someone without a supplied task; no empirical advantage over asking directly is asserted. |

The prior repository's [subject activities interface](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3682abf/tools/engines/subject_activities/README.md) supplies supports and blockers as interests, and its [design clarifications interface](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3682abf/tools/engines/design_clarifications/README.md) begins with a task grammar. The [earlier Q167 bundle](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/docs/research/responses/pending/Q167-reproducible.zip) solves the quotient/native-realization problem under its declared purposes. Those are useful conditional methods; they do not settle this follow-up's purpose-selection gap.

Here the added construction/inspection language is public and uniform. Source tables determine whether there is a useful saving, which native fields an effect view loses, the minimum witness experiences, and whether the generated guarantees can coexist. The policy still reflects explicit values. If a reader declines those interests, the result is not evidence that the reader is mistaken.

The completed interface establishes attainable native capabilities. The inspection facts, executions, and bounds are checked. It does not establish what people value, understand, remember, or learn.

## 12. Inspectable figures, implementation, and replay

The deliverables are:

- `Q167-purpose-explorer.html`: one self-contained interactive file, with nine source/resource cases and native tables.
- `Q167-purpose-choice.svg` and `.png`: attained-profile matrices for the two principal subjects.
- `Q167-native-encounters.svg` and `.png`: fresh native execution trees, with original recorded evidence labelled separately.
- `engine.py`: generic native-table compiler; no subject-name or operation-name branches.
- `inputs.py`: native table generation only.
- `checker.py`: independent mathematical checker.
- `render.py`: generic interactive renderer and exact static figures.
- `check_interaction.js`: execution of the actual inline interface logic in a minimal DOM harness.
- `verification/`: complete native inputs, producer outputs, independently renamed cases, and receipts.
- `README.md`: schema and reproduction instructions.

From the extracted bundle:

```bash
python3 checker.py suite --work-dir verification
python3 render.py --reports verification --out .
node check_interaction.js
```

For a single accepted finite subject:

```bash
python3 engine.py discover verification/C5_AJ.input.json result.json --calls 3 --bits 3
python3 checker.py audit verification/C5_AJ.input.json result.json
```

The checker imports no producer code. It enumerates syntax using bounded Polish-prefix streams and parsing, while the producer uses native-call size buckets. It recursively executes every independently generated term on every assignment, while the producer composes cached child-function vectors. It checks all minima, strict savings, every inspection, all minimum witness ties, emitted native step traces, classifiers, attainable profiles, bit thresholds, maximal bundles, decisions, baseline congruences, and charged counters.

All **32 outputs** passed: sixteen native/resource cases and one consistently renamed copy of each. Across the sixteen originals there are 671 admitted term records, 5,064 minimum witness pairs, 41 selected pairs with full traces, 2,090 emitted native replay nodes, and 19,331 native table calls in independent complete-function evaluation. The other 5,023 minimum pairs are checked against those independently computed complete functions. The renamed cases repeat these checks. Five deliberate corruptions are rejected: an incorrect function, minimum cost, omitted minimum witness, incorrect joint message count, and an unattainable joint-design claim.

The interface check executes the actual JavaScript for nine source cases, 28 nonempty bundle figures, 1,566 captures, and 99 minimum-recipe executions. It checks 2,744 native trace assignments and counts actual table reads during recipe execution and drawing; drawing reuses the recorded node values without repeating the native calls. It also verifies equal decoder-visible results for equal messages, original-selector erasure, erasure when budgets change, rejection of unaffordable builds, and the fresh native examples. This is a logic check in a minimal DOM harness; browser layout was not tested. Both static SVG figures were rendered and visually inspected.

## 13. Requirement closure

| Request in the follow-up | Resolution |
| --- | --- |
| Starting input and ordinary limits | Finite native tables; generic recorded call trees and node inspections; \(L\), \(b\), and separately charged public computation (§2, §10). |
| Different independently specified native structures | Unary prime cycle and binary set union, with comparator, law-change, arity, constant, and empty-signature controls (§7–9, replay). |
| No supplied output activities or source-purpose dictionary | Offers generated from strict native savings and least-cost failed factorization; labels uninterpreted; ties retained (§3–4). |
| Familiar principle empty or missing a capability | Cycle has no proper nonconstant quotient; union's multiple summaries all lose recorded root evidence; addition has no strict call saving (§7–9). |
| Different derived purpose and attainable native use | Recover generated original-record fields using compiled exact-profile decoders (§3, §7–9). |
| Purpose loses rationale | Advance-only cycle at three calls has injective \(E\), no savings, and no lost field (§7.4). |
| Incompatible designs and actual clarification | Eleven required cycle profiles exceed eight messages; one binary future-contract choice is necessary and sufficient within the two-contract promise (§5–7). |
| Fresh figures and native results | Fresh \(JAA\), binary union, and swapped addition arguments; different decoded constructions/fields and explicit loss (§7–9, figures). |
| Shared rule and transfer proof | Path-separation theorem, exact-profile theorem, clarification criterion, and renaming invariance (§4–6). |
| Baselines and full costs | Catalogue, enumeration, native record, symbolic work, and direct task elicitation; discovery, drawing, recovery, and execution charged (§10–11). |
| Source-level replay | Complete producer, independent checker, interactive artifact, figures, and verification receipts (§12). |
| Human value and learning claims kept separate | Explicit choice principles and conditional contracts; no empirical claim about reader preferences or learning (§2.4, §11). |

There is no remaining mathematical design decision within the promised finite interface that is hidden behind an assumed preference. The procedure either constructs an exact feasible design, returns a concrete clarification with certified consequences, certifies the absence of its stated rationale, or identifies the exact resource obstruction.
