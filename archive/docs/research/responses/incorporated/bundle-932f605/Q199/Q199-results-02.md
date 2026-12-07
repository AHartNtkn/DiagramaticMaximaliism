# Q199 request 02 — native constructions, prospective handoffs, and the unresolved general claim

## 1. Status

The general commission is **not fully resolved**. The earlier evidence establishes sound verification of complete native answer histories, relative completeness under supplied operational semantics, fair certified search, and useful particular handoffs. Those results do not establish the additional passage requested here: obtaining a sufficient interpretation from an independently supplied native brief while accounting for the actual resources of design and use.

This report adds a precise construction over arbitrary native witness domains with finite native question and reply sets, automatic product-factorization, residual-state and affine-basis constructions, three original independently authored native briefs, and a fourth later brief whose native purpose is selected before drawing. Two separate AI designers use the method frozen before the parent read the initial briefs. Finished diagrams, complete code, exact proofs/checks, separate recipient records, successful uses, failed resource trials and repaired accounting are supplied. The report also identifies the general obligation these results do not discharge. A missing proof is retained as missing evidence; it is not called an impossibility.

The previous report's assertion that the general constructive account was complete is stronger than its proof. Its coverage quantifies over operational contracts, finite implementations, and obtainable certificates. Request 02 asks how a designer obtains the contract and useful implementation from the earlier starting point. Moving that choice into an input premise does not supply the requested construction. This objection does not require a total feasibility decider, a unique best picture, or a universal speedup.

### What was inherited

The exact prior archive was retrieved and its Git blob SHA checked against the file at the referenced commit:

`0f9b0adae6865b4e7f0c8aaff2a6ead9b30df1c9`.

It is 18,651,795 bytes. Its whole-history calculus, acceptable-policy intersection criterion, three-set counterexample to pairwise tests, fair search, native-protocol compiler, and affine handoff are prior results. None is counted here as a new resolution of upstream discovery.

## 2. A construction whose substantive inputs are native statements

### 2.1 Independently fixed scope

Let `Z` be any native domain, finite or infinite. Let `W(z)` specify admissible witnesses. Fix native questions `q_1,...,q_m`, each with a finite reply set `A_i`, and a native relation `R_i(z,a)` specifying when reply `a` is valid for question `i` using witness `z`.

The intended use is fixed before drawing: constraints refer to these replies, a positive existential answer must use one witness satisfying all constraints, and an identified witness must remain identical across subsequent readings. Before commitment, the reader may search all rows for a jointly valid reply tuple. After commitment, the basic construction supports projections and tests of that chosen tuple. If valid replies are multivalued and the task asks about other valid replies of the same witness, use the complete-profile variant below. Any additional native joint constraint must be included in the joint native predicate; validity of separate marginals cannot substitute for it. If the task asks about an unknown actual witness, §2.4 applies. If a decision precedes a future observation, §2.5 applies.

Every relevant witness must admit a reply in every column. If a native question can be undefined, its reply set must include a specified undefined value, or the native purpose must explicitly restrict which witnesses it concerns. Otherwise an unrelated undefined question can wrongly remove a valid witness from an existential answer.

Let

\[
A=\prod_{i=1}^{m} A_i,\qquad M=|A|=\prod_i |A_i|.
\]

For every candidate tuple `a=(a_1,...,a_m)`, generate the statement

\[
\Phi_a\equiv
\exists z\;\left(W(z)\land\bigwedge_{i=1}^{m}R_i(z,a_i)\right).
\tag{1}
\]

These statements mention the subject, the native questions, and their replies. They mention no mark, position, visual relation, renderer, or reader impression. The list is generated before a useful graphical interpretation is known.

Settle each statement by native mathematics or lawful evidence. In the decision-only mode, a row denotes a proved jointly realizable reply tuple and no identified native witness is claimed. When the task requires commitment to an identified native witness or recovery of one, obtain an executable selection `tau(a)` for each true statement and price its selection, retention and output. A nonconstructive existence proof does not by itself supply these operations. If a statement is unsettled, retain that precise uncertainty.

### 2.2 Fixed construction

Order reply tuples by fixed orders on the reply sets. Create one horizontal row for each proved-true tuple. Column `i` is named by native question `q_i`; the entry at row `a`, column `i` is `a_i`. In witness mode a persistent row label refers to the selected `tau(a)`. If recovering that witness requires more data, display or otherwise supply those data through a permitted operation and charge their size and retrieval cost. In decision-only mode the row asserts (1), without pretending that a native witness has been selected or output.

A later conjunction of constraints selects rows satisfying all the relevant column conditions. Reading several columns on one selected row uses one native witness. Selecting another row is a new selection; it cannot silently replace a previously committed witness.

Distinct rows need not denote distinct native witnesses when a witness permits several reply tuples. One representative per tuple does not enumerate every witness, count witnesses, or recover an independently chosen actual witness. Those would be additional native requirements.

### 2.3 Theorem and proof

**Theorem.** Under the native premises above, once every statement (1), every required witness extraction, and the actual display/reader capacity checks have been discharged, the fixed construction supports every existential conjunction of reply constraints by testing the full set of rows, and supports subsequent projections/tests of a committed reply tuple. For functional reply relations, those tests give the corresponding native facts about its selected witness. No additional graphical invention is needed within this scope.

**Soundness.** A surviving row `a` satisfies the query's column constraints. Its proved statement (1) implies that one native witness satisfies the requested conjunction. In witness mode, its referenced `tau(a)` satisfies `W(tau(a))` and every `R_i(tau(a),a_i)`; subsequent readings from that same row continue to use that same selected witness. Decision-only mode does not strengthen existence to executable witness recovery.

**Completeness.** Suppose a native witness satisfies a requested conjunction. By reply totality, choose valid replies for every other question as well. The resulting complete tuple proves its statement (1), so the construction has a row with that tuple. It survives the query's constraints. Therefore, after all candidate tuples have been decided, absence of a surviving row proves that no qualifying witness exists.

For Boolean native predicates `P_i`, put `A_i={0,1}` and `R_i(z,b)` equal to `P_i(z) iff b=1`. At most `2^m` native existence statements then determine every realizable truth pattern, even when `Z` is infinite. Any later Boolean expression over those predicates is evaluated on complete rows; its own evaluation cost must fit the reading budget.

**Multivalued replies.** A single row can select one valid reply without listing all valid replies of its witness. To support the latter use, create a Boolean column for every native predicate `R_i(z,a)` with `a∈A_i`. For every bit pattern `b`, generate

\[
\Psi_b\equiv\exists z\left(W(z)\land
\bigwedge_{i,a\in A_i}\bigl(R_i(z,a)\leftrightarrow b_{i,a}=1\bigr)\right).
\]

There are at most `2^(sum_i |A_i|)` such native statements. A selected true row now gives the complete finite reply sets of its selected witness, so membership questions about alternative valid replies do not require switching witnesses. The same soundness, completeness and cost argument applies with `sum_i |A_i|` Boolean columns. This extra cost is explicit.

Alternatively, retain a general native whole-tuple predicate `G(z,a)` in place of the conjunction in (1) when the task imposes further correlations among replies. In that basic variant, a partial query asks whether it has a `G`-valid complete extension; marginal reply totality alone does not ensure one. If postcommitment queries concern alternative jointly valid complete replies, make Boolean columns `G(z,a)` for every `a∈A`. This costs `M` columns and at most `2^M` native existence statements. The smaller marginal profile does not encode arbitrary extra correlations imposed by `G`.

**Costs.** Write `N≤M` for the number of true tuples, `d(a)` for the actual cost of deciding (1), and `w(a)` for the required witness extraction and transfer cost. Native preparation costs

\[
\sum_{a\in A}d(a)+\sum_{a:\Phi_a}w(a).
\tag{2}
\]

The display uses `Nm` reply entries, `m` question labels, `N` persistent row labels, and the data required for witness readback. Character length, font size, margins, and physical page capacity are additional finite checks; one identifier cannot conceal an uncharged large witness.

If locating the requested columns costs `ell`, reading and testing an entry costs `rho`, moving to the next row costs `alpha`, and witness readback costs `omega`, a conjunction involving `k` columns has the conservative scan bound

\[
\ell+N(k\rho+\alpha)+\omega.
\tag{3}
\]

These are sufficient bounds for this construction. They are not lower bounds for all possible diagrams.

### 2.4 Unknown actuality

Suppose the actual witness `z*` is unknown and the evidence gives only `E(z*)`. For Boolean predicates retain the entire set

\[
V_E=\{v\in\{0,1\}^m:
\exists z\,[W(z)\land E(z)\land\bigwedge_i(P_i(z)\leftrightarrow v_i=1)]\}.
\]

A claim about `P_i(z*)` is established only if it is true in every retained native alternative. A mixed column does not justify choosing a convenient row and calling it actual.

For example, if the legal truth tuples are `(1,0)` and `(0,1)`, each predicate is possible, neither is known true of the actual witness, and their conjunction is impossible. Independent selection from the two marginal columns would fabricate a witness with tuple `(1,1)`.

The needed clarification is native: must the answer describe the actual record, or may it construct any qualifying record? It does not ask the person to choose an already successful picture.

### 2.5 Timing

A relation of successful complete tuples is insufficient when choices must precede observations. Suppose a bit `x` must be chosen before a concealed bit `e` is revealed, and success means `x=e`. The relation has rows `(0,0)` and `(1,1)`. Nevertheless,

\[
\forall e\,\exists x\;(x=e)
\quad\text{does not imply}\quad
\exists x\,\forall e\;(x=e).
\]

The first statement is true; the second is false. Selecting a matching row after learning `e` changes the permissions.

For a bounded native protocol the finite extension must use nonanticipating policies. Each policy assigns an action only to the observation history available at that time. Its native validity statement quantifies over every lawful environmental continuation. With `H` possible decision histories, at most `a` actions at each, and `L` complete environmental traces, brute force has at most `a^H` policies and `a^H L` policy/trace checks, before native realizability costs. Compiling such a policy is part of the previously solved bounded-protocol result; it is not a new closure argument.

### 2.6 A further construction from native coordinate independence

The full relation grid can be compressed without asking a designer to supply its factorization. Let a nonempty finite relation `R` consist of tuples indexed by `I={1,...,m}`. For `S` a subset of `I`, define `splice_S(x,y)` by taking the coordinates in `S` from `x` and the others from `y`. Test the native statement

\[
\forall x,y\in R,\quad\operatorname{splice}_S(x,y)\in R.
\tag{4}
\]

This is equivalent to `R=projection_S(R) × projection_(I minus S)(R)`, with coordinates assembled at their original indices. Product equality permits every splice. Conversely, every tuple in the product has its two restrictions extended by some `x,y` in `R`, and their splice recovers that tuple.

**Finest-factor theorem.** The subsets satisfying (4) form a Boolean algebra. Their nonempty atoms give the unique finest partition `P` for which `R=product_(B in P) projection_B(R)`.

The empty and full subsets satisfy (4). Complementation exchanges `x,y`. Closure under intersection follows from

\[
\operatorname{splice}_S(\operatorname{splice}_T(x,y),y)
=\operatorname{splice}_{S\cap T}(x,y).
\]

These operations also give closure under union. The atoms of this finite Boolean algebra therefore partition `I`. To combine any chosen projected tuples on the atoms, begin with a member of `R` and splice in one chosen restriction at a time. Every step remains in `R`, and disjoint earlier restrictions are preserved. This proves product equality. Every block of any exact product partition satisfies (4), so every atom lies within one such block. The atom partition is thus the unique finest exact product partition.

The construction enumerates native subsets, tests (4), derives the atoms, and draws one fixed relation grid for each atom. A later coordinatewise conjunction is satisfiable exactly when each factor retains a row. Concatenating the chosen factor rows produces one complete tuple; that tuple is retained as the witness. If the native witness is instead a separately identified `z` whose replies form that tuple, executable native recovery of one such `z` is still necessary and priced. Independent factor representatives do not by themselves identify one `z`.

With `N=|R|`, exhaustive construction uses at most `2^m N^2` native membership tests and `m 2^m N^2` coordinate copies, plus atom formation, projections and deduplication. Membership costs and coordinate lengths are explicit. A compact native proof may discharge (4) more cheaply; that proof's acquisition cost is charged. Let `n_B=|projection_B(R)|`. The display uses

\[
\sum_{B\in P}|B|n_B
\]

reply cells, plus labels, instructions and witness-output data. If a query restricts `k_B` coordinates of block `B`, a sufficient scan bound is `location_cost + sum_B n_B(k_B rho + alpha) + output_cost`. Full tuple output costs at least its `m` coordinate outputs under the stated scalar model.

For the Boolean cube this gives `2m` reply cells instead of `m 2^m`. A five-coordinate example with `x_1=x_2`, unrestricted `x_3`, and `x_4<=x_5` has 12 native tuples. The fixed factor construction derives blocks `{1,2}`, `{3}`, `{4,5}` and reduces 60 reply cells to the following 12 cells. One row is selected from each table; their coordinates form one tuple.

| x_1 | x_2 |
|---:|---:|
| 0 | 0 |
| 1 | 1 |

| x_3 |
|---:|
| 0 |
| 1 |

| x_4 | x_5 |
|---:|---:|
| 0 | 0 |
| 0 | 1 |
| 1 | 1 |

For the later native requirements `x_1=1` and `x_5=0`, the first and third tables force `(x_1,x_2)=(1,1)` and `(x_4,x_5)=(0,0)`; either second-table row is legal. Choosing `x_3=0` yields `(1,1,0,0,0)`. Subsequent readings use this entire committed tuple. Complete code in `factorization_check.py` verifies this example and all 255 nonempty three-bit relations; `final-closure-audit.md` gives the full proof and costs. This extension was developed after the original trials and was not part of their frozen instructions.

### 2.7 Derive states from native continuation equality

A further theorem handles correlations that cannot be separated into coordinate products. Fix an exact native relation `R` on `m` Boolean coordinates, in an independently fixed input order. For a prefix `p` of length `i`, define its residual predicate on the remaining coordinates by

\[
R_p(u)\iff p\mathbin{\cdot}u\in R.
\]

Ask the native question `E_i(p,q): for every remaining suffix u, R_p(u)=R_q(u)`. This question mentions native tuple membership and continuation, with no graphical relation. Its evaluation may require exponential finite enumeration or a separately supplied native lemma; neither cost is free.

Begin with the empty prefix. At each depth append zero and one to each retained prefix representative. Compare a candidate with the next layer's representatives using `E`, retain it only if none is equal, and record the two resulting target identifiers. At the final layer record native membership. The renderer is fixed: one named row per retained representative, with the zero target, one target and terminal truth field.

The decisive proof is a congruence. If `R_p=R_q`, then `R_(p·b)=R_(q·b)` for either bit `b`, because the old equality applies to every suffix beginning with `b`. Induction therefore proves that the constructor retains exactly one representative of every residual predicate at each depth. Following the targets on an actual input gives exactly its native membership result.

This construction is width-minimal among deterministic fixed-order readers whose entire data-dependent state at each depth is one explicit node. Two unequal residuals have a common suffix requiring different answers. Merging their prefixes into one state would force the same answer on that suffix, contradicting correctness. This is a restricted reader theorem, not a lower bound on every printed diagram with additional writable memory.

The same table supports a later complete constraint vector in `{0,1,*}^m`. Mark terminal truth values as LIVE; work backward, marking a state live exactly when some allowed outgoing bit leads to a live state. If the root is false, no satisfying tuple exists. Otherwise follow a permitted live edge at each step, choosing zero first, write the entire resulting tuple and retain it. Reverse induction proves the LIVE assertion; forward induction proves that the selected whole tuple belongs to `R`. No coordinate is justified by a different native witness. If the tuple describes another native witness `z`, executable recovery and retention of that same `z` still require the native selection operation from §2.1. The backward pass requires the whole constraint vector before output choices; it does not authorize anticipation of later constraints.

Let `w_i` be the number of residual predicates at depth `i`, `S=sum_i w_i`, `N=sum_(i<m)w_i`, and `t=w_m<=2`. Construction makes at most `sum_(i<m) 2w_i w_(i+1)` native residual-equality queries and copies at most `sum_(i<m) 2w_i(i+1)` prefix coordinates, in addition to actual native proof/evidence work. The fixed table has `S` state identifiers, `2N` targets, `t` terminal values and `S` LIVE positions. Fonts, characters, instruction text, labels, paper and witness output remain explicit capacity costs.

The complete literal completion procedure has a proved post-teaching bound of

\[
L=11N+5t+23m+12
\]

logical word actions, charging query/display/workspace reads, writes, Boolean operations, branches, register copies, complete native output and loop control. This is a different cost model from B3's two numerical counters. Indexed location is an additional premise; without it, a specified row scanner gives the conservative sufficient bound `(4(S+2m)+4)L`. Instruction learning, the retained layer-width profile, identifier bit lengths and physical time are separately accounted for in `final-program-closure-attempt.md`.

For even parity, the native identity `parity(p·u)=parity(p) xor parity(u)` proves that two prefixes have equal residuals exactly when their parities agree. The generic constructor thereby discovers the two classes without receiving state names or a diagram. For eight bits it produces 17 state rows, makes 29 native equality queries, copies 142 prefix coordinates and supports all 6,561 partial queries within 371 logical word actions before location. The fixed scanner's sufficient bound is 50,456 actions. Neither number is represented as a 24-operation B3 result or a human time result.

Complete code also checks all 256 three-bit relations, including the empty relation, and their 6,912 partial queries. The native theorem rests on the proofs above. The two finished example figures and the final accepted snapshot are in `residual-program-examples/` and `residual-program-final-results.json`. Earlier 360-action and intermediate maker-cost records are preserved as superseded attempts; the final count includes the omitted loop initialization. This is later mathematical work, not a theorem retroactively supplied to the initial designers.

### 2.8 Derive an affine worksheet from native closure

The fourth construction begins with a native relation `R` on `m` bits, supplied by laws or lawful exact evidence. No matrix, basis, program or visual interpretation is supplied. A later legal query is a partial vector `q` in `{*,0,1}^m`, disclosed before witness selection. The requested result is either a complete tuple in `R` satisfying every specified coordinate, or a proof that none exists. The native witnesses here are those bit tuples themselves; a tuple that merely denotes another native witness still requires a separately priced lift. Converting a list with duplicate or contradictory requirements to this partial-vector format is additional work.

The maker first settles emptiness. An empty relation gives a constant negative answer. In the nonempty case, obtain an anchor `a` in `R` and prove the native closure law

\[
x,y,z\in R\ \Longrightarrow\ x\mathbin{\oplus}y\mathbin{\oplus}z\in R.
\]

Starting with no directions, generate successive native questions

\[
\exists x\in R:\quad x\mathbin{\oplus}a
\notin\operatorname{span}_{\mathbb F_2}(B).
\]

A positive answer must supply such a tuple. Append `x XOR a` to `B`; a negative answer terminates extraction. There are at most `d+2` existence/witness questions including the initial anchor query, where `d<=m` is the resulting dimension. This counts native obligations, not their proof or acquisition cost. Closure, each existence decision, witness transfer and finite-bit span work are charged separately.

For correctness, let `L={x XOR a : x in R}`. It includes zero, and ternary closure implies that it is closed under binary XOR, so it is a vector subspace. Each new direction lies in `L` outside the previous span. A final negative answer proves that the span equals `L`. Thus

\[
R=\{a\mathbin{\oplus}B\lambda:\lambda\in\mathbb F_2^d\}.
\]

The fixed renderer places native coordinates in rows, extracted directions in columns, and the anchor in a separate column. For each specified `q_i`, the reader writes the equation `B_i lambda=q_i XOR a_i`; an unspecified coordinate contributes a zero equation. Explicit scalar Gauss–Jordan loops either find a contradiction or set free coefficients to zero and recover pivot coefficients. The reader then computes and writes every bit of `a XOR B lambda`. Elementary row operations preserve the coefficient solutions, proving the returned tuple satisfies both the native relation and the query. After commitment, later tests read that same retained tuple; they do not solve again and silently select a different witness.

Under the explicit logical-word model, a conservative complete bound is

\[
L(m,d)=512(m+1)(d+1)^2.
\]

The ledger includes source/mode/input checks, every cell read and write, scalar Boolean operation, loop test and update, row swap, pivot search, contradiction test, coefficient selection, full output and retention. Its stated macro charges are seven word actions for an indexed read/write/output, six for an arithmetic/Boolean operation or comparison-and-branch, and four for assignment; a complete `n`-iteration loop costs at most `10+12n`. These are an explicit formal model, not human timing observations. If every logical action has additional location cost at most `ell`, `(1+ell)L` is a sufficient combined bound, including instruction location. A sharper data-access-only formula requires separately justified instruction access. The complete word widths, workspace, phase proof, later retained-witness tests and maker-cost qualifications are in `final-native-program-attempt.md` and the independent `final-affine-review.md`.

The immutable anchor and basis use `m(d+1)` native bits before labels and instructions. The working equations, coefficients, pivot indices, input, retained tuple and bounded control registers are additional storage. The fixed worksheet and complete executable extraction/checker are supplied; neither a row XOR nor a row swap is treated as one scalar act.

For a concrete family, take native coordinates `x_1,...,x_n,y_1,...,y_n`, with `n>=2`, and impose `y_i=x_i XOR x_(i+1)` for `i<n`, and `y_n=x_n`. Each minimal parity equation forces its coordinates to belong to the same independent product factor; their overlapping supports connect all coordinates. The product construction therefore retains one factor with `2^n` rows. With all `x` bits before all `y` bits, invertibility by backward substitution gives `2^n` distinct residuals at the middle cut. The affine worksheet instead uses `2n(n+1)` native data bits. At `n=4`, these counts are 128 full-grid reply cells, 16 middle-cut residuals and 40 affine data bits. The source equations themselves also permit a simpler native algorithm; no claim of universal optimality follows.

This is later mathematical work, not part of the method originally handed to the designers and not a fresh recipient trial. It supplies a fourth completed relative construction once its explicit native premises and sufficient resources are available. It does not turn a list of covered native families into a general adequacy theorem.

The completed checker examines all 256 relations on three bits, all 1,404 partial queries for the 52 affine relations including the empty relation, all 6,561 partial queries for the eight-coordinate chain, all 6,561 subsequent tests of one retained witness, and its eight coordinate projections. For the chain it records a maximum of 9,646 weighted word actions and 564 indexed accesses, below the sufficient bound 115,200; later retained-witness tests require at most 407 and one projection with an explicit zero-based selector at most 106. Interpreting coordinate names or converting a different index convention is additional work. These are formal weighted traces, not human reading costs. The final clarified worksheet is 1280 by 900, with minimum nominal EM 16 and 1,793 visible characters; its selector convention is printed explicitly. Earlier rendering and JSON-comparison failures are preserved. The final code verifies the current script, figure and bundled-font identities without modifying them.

## 3. The discovery procedure actually handed to the designers

The complete method is retained as `method-v1.md`. Its SHA256 is

`d2af1888b578cafd5ddeecfed37c891f382a5b870b5bbb0780371ff85cd288e8`.

It was frozen before the parent read the new briefs. The procedure required the following work, with every substantive contribution recorded.

1. Preserve the native specification, permitted changes, actor permissions, observation timing, intended result, error contract, reader knowledge and resource counts. Do not change the remit after a candidate fails.
2. Write the native answer relation and every equality of witness identity required across answers. Separate actuality, possibility, a newly chosen construction, and a universal claim.
3. Find evidence-compatible native cases requiring incompatible answers. If approximate or multivalued answers are allowed, test the intersection of full acceptable-answer sets; pairwise agreement is not sufficient.
4. Derive a faithful default from an explicitly computed finite native relation. That is the default in the frozen method. The generated existential-decision construction in §2 is an additional formal extension, not a theorem retroactively supplied to these designers. Failure of the frozen default's applicability or capacity is recorded as its failure, not as impossibility of the task.
5. Derive a competing arrangement by justified rewriting: scalar bounds on a common calibrated scale, finite relation incidence, step-indexed states, or finite membership operations. Any additional geometric idea must be named as a designer contribution. The method does not claim this list is exhaustive.
6. Freeze the actual marks. Let a different recipient use only the public brief and visible marks on later questions. Test a source or purpose change and a stopping decision. Compare with direct native reasoning and a strong prepared alternative under the same permissions.

An unsettled purpose is handled by a native distinction: for example, actual history versus any possible history, exact threshold judgment versus bounded numerical estimate, or acceptance of a retained run versus optimality after an edit. The method can present separately warranted alternatives when no preference is given. It does not prove that every open mathematical interest yields an adequate finite query family through a bounded number of such exchanges.

## 4. The four-mark control

The supplied parity test is a control, not evidence of new interpretation discovery.

A leaf in a comparison tree determines a partial order on the four named marks. If it leaves more than one total order possible, choose any compatible total order. Some adjacent pair in it must remain incomparable: if every adjacent pair were forced in that order, transitivity would force the whole total order. Exchanging that incomparable adjacent pair preserves every observed comparison and reverses parity. A correct parity leaf must therefore determine one of the 24 total orders.

A binary tree of depth four has at most 16 leaves, so four comparisons cannot suffice. The comparison network on slots

`(1,2), (3,4), (1,3), (2,4), (2,3)`

sorts all 24 orders in five comparisons. The executable control checks all orders and also solves the exact finite minimax recurrence, evaluating 219 distinct evidence states and obtaining optimum five.

If the maker receives the complete order before preparation, it can compute parity and display one of two known marks. The reader then needs one mark reading. The supplied implementation computes parity with six pair tests; that preparation is not a source observation granted to the comparison-only reader. A single source-question budget and a single late reader-inspection budget describe different tasks.

The same script checks the acceptable-answer sets `{u,v}`, `{v,w}`, `{u,w}`: every pair intersects but the total intersection is empty. It also checks the two-witness and causal-bit examples above. These controls distinguish an actual information obstruction from a failed implementation or a timed-out search.

## 5. B1: a fixed scheduling insight

### Native remit and discovery

The independent author supplied nine released jobs on one preemptive processor. The reader needed the exact least constant speed, a lower-bound argument and a feasible schedule at that speed, and a decision about speed two. The source table, permissions, one-page capacity, and scalar-operation budget were fixed before depiction.

The decisive native calculation is local workload. Jobs J3, J4, J5 and J6 must receive all their work during `[3,9]`. Their work is `4+4+3+2=13`, while that interval supplies at most `6s` work. Thus

\[
s\ge13/6.
\]

Total workload divided by the full horizon gives only `24/12=2` and misses this obstruction. The completed figure highlights the compulsory interval and displays an exact schedule, so the lower and upper arguments concern the same source version.

### Upper certificate

Run the following intervals at speed `13/6`; idle otherwise.

| Job | Start | End |
|---|---:|---:|
| J1 | 0 | 18/13 |
| J2 | 18/13 | 30/13 |
| J9 | 30/13 | 36/13 |
| J3 | 3 | 63/13 |
| J4 | 63/13 | 87/13 |
| J5 | 87/13 | 105/13 |
| J6 | 105/13 | 9 |
| J7 | 9 | 129/13 |
| J8 | 129/13 | 147/13 |

For every row, its start is at least the native release, its end is at most the deadline, and `(13/6)(end-start)` equals the required work. Consecutive intervals do not overlap. Every job is served once. These direct checks establish feasibility without requiring the reader to know a general scheduling theorem.

Therefore `s*=13/6`. Speed two supplies only 12 units in `[3,9]` and fails.

The diagram is a one-off certificate for S1. A new job or changed work requirement is a new source version requiring a new check. Finishing the S1 brief does not require a reusable scheduling language or an optimizer for every future job set.

## 6. B2: retain one accepting automaton run

### Native selection

The independent author supplied the word `abababab`, a finite automaton, and a rule selecting a minimum-cost accepting run, with transition-ID lexicographic order breaking ties. Transition IDs e14 and e15 denote distinct records despite equal source, letter, target and cost.

The selected transition tuple is

\[
w=(e01,e09,e03,e09,e03,e09,e04,e14).
\]

Its state tuple is

\[
(S,A,C,A,C,A,C,B,F),
\]

and its total cost is nine. Every accepting eight-step run has seven transitions of cost at least one and a final transition of cost at least two, so its cost is at least nine. This run attains that bound.

For lexicographic minimality, the first six steps choose the least-ID transitions compatible with cost nine and eventual acceptance. At step seven, e03 would lead to A and force final transition e11, making total cost ten; e04 leads to B, and e14 precedes e15. Thus the displayed tuple is the selected native witness.

### Why the arrangement is indexed by step

The diagram gives each step a separate indexed row with its source state, transition ID, target state, cost and prefix cost. The state C is the same native state at steps two, four and six; those are distinct positions in the run, not three distinct native states. Transition e09 is the same transition record used at three step indices. Collapsing these indices would lose the ordered witness and its cost accounting.

Every later lookup refers to this tuple. A prefix total permits interval cost `P_b-P_(a-1)`. Other nonempty subsets require adding their listed step costs; the empty subset has cost zero and needs no addition. A reverse index lists all step indices at which each transition ID is used.

### Changes without witness substitution

If one transition's cost changes from `c_old` to `x` and it is used `n` times by `w`, the retained run's new cost is

\[
9+n(x-c_{old}).
\]

A cost edit does not change its sequence of states or its acceptance. It can change optimality. The artifact supplies exact intervals of `x` for which the same run remains minimum-cost, derived from comparison with every accepting run.

For any competitor `v`, write its cost after that single edit as `b_v+k_v x`. The retained run remains minimum-cost exactly when

\[
b_w+n x\le b_v+k_vx\quad\text{for every accepting }v.
\]

Intersecting these one-variable linear inequalities with the permitted nonnegative integer costs gives the displayed intervals. The complete program enumerates the accepting runs and verifies the intervals; the inequalities justify all allowed cost values, not merely a sampled numeric range.

Deleting a transition unused by `w` leaves `w` accepting and optimal at cost nine: deletion removes competitors and retains a former optimum. Deleting a transition used by `w` makes this tuple invalid; another run must be given a different witness name. The cost-sensitivity table certifies minimum cost, not a new lexicographic winner, and does not certify several simultaneous cost edits. The native brief also permits statements about `w` without bounding their complexity. The artifact supplies bounded atomic procedures; it does not prove that every arbitrarily complicated statement fits the 40-retrieval/30-operation limit. Successful later examples do not close that broader clause.

## 7. B3: an unknown function after observations stop

### Native access

The source is a `[0,1]`-valued 1-Lipschitz function on `[0,1]`. The maker receives eight fixed exact samples at odd multiples of `1/16`, then the sensor closes. It cannot inspect the actual function between those positions. The task asks for a whole-interval mean estimate with error at most `1/25`, cell-mean estimates with error at most `1/16`, and warranted exact judgments where possible.

The values, in units of `1/32`, are

`16,17,18,17,16,15,14,15`.

An interpolating line through the observations is one compatible function, not the observed function. Treating that line as actual would introduce unsupported information.

### Deriving the attainable bounds

For samples `(x_i,y_i)`, define

\[
L(x)=\max\left(0,\max_i(y_i-|x-x_i|)\right),
\qquad
U(x)=\min\left(1,\min_i(y_i+|x-x_i|)\right).
\tag{4}
\]

The Lipschitz inequality gives `L(x)≤f(x)≤U(x)` for every compatible function. Each term in either finite maximum or minimum is 1-Lipschitz, and taking a finite maximum or minimum preserves that bound: apply the common inequality at two arguments and then take the maximum or minimum. The sample consistency inequalities imply `L(x_i)=U(x_i)=y_i`. Thus L and U are themselves compatible whole functions.

Every convex combination `(1-t)L+tU`, for `0≤t≤1`, is compatible as well. Consequently, the interval between their integrals is the exact attainable interval for any requested mean. This does not say that independently selected point values between L and U form a jointly legal function; that distinction is stated on the figure.

### Exact whole-mean calculation

Adjacent samples are separated by `h=1/8` and differ in absolute value by `d=1/32`. On an interior sample gap, the upper and lower integrals are centered at the trapezoidal integral, with half-width

\[
\frac{h^2-d^2}{4}=\frac{15}{4096}.
\]

There are seven such gaps. Each outside segment has length `1/16` and contributes half-width `(1/16)^2/2=1/512`. The center is the sample average, namely `1/2`. Therefore

\[
\mu_{[0,1]}(f)\in
\left[\frac{1927}{4096},\frac{2169}{4096}\right],
\qquad
m=\frac12,\quad
\varepsilon=\frac{121}{4096}<\frac1{25}.
\tag{5}
\]

Both endpoints are attained by L and U. Every lawful maker receives the same eight observations for these two functions, so any result based only on the permitted evidence must accommodate both. For any estimate `m`, at least one of its errors at the two endpoints is at least half their separation, `121/4096`. Equation (5) attains that bound. This is a lower bound for every permitted deterministic estimate from these observations, independent of the chart vocabulary. It also excludes a smaller probability-one error guarantee for each source: the two probability-one success events would have a probability-one intersection, where the same contradictory pair of bounds would apply.

A simpler constructive estimate already meets the requested tolerances: use the midpoint sample in each cell of length `1/8`. Its mean error is at most

\[
\frac1{1/8}\int_{-1/16}^{1/16}|t|\,dt=\frac1{32}.
\]

Averaging those eight cell estimates gives the same `1/2` whole estimate with error at most `1/32<1/25`. The sharp envelope calculation improves the certificate and permits exact threshold judgments; the useful positive result does not depend on pretending exact reconstruction is possible.

### Exact decisions and limits

For a quantity with an attained range `[lo,hi]`, the claim `value>q` is true for every compatible source if `q<lo`, false for every compatible source if `q≥hi`, and undetermined by evidence otherwise. Equality to `q` is established only when `lo=hi=q`; it is impossible if `q` is outside the range. The remaining equality cases have compatible sources that disagree.

At an arbitrary rational point between adjacent samples `(a,A)` and `(b,B)`, the exact bounds are

\[
lo=\max(A-(t-a),B-(b-t)),\qquad
hi=\min(A+(t-a),B+(b-t)).
\]

Before the first sample or after the last, use the nearest sample and distance. The range clipping in (4) is inactive for this particular data. At a sampled position the value is exact.

The whole-domain maximum has attained range `[9/16,39/64]`. The lower endpoint is forced by the largest observed value and attained by L; the upper is the largest peak of U.

The figure supplies all nine commissioned mean rows, arbitrary-point bounds and the whole-domain maximum. Its bounded-cost procedure does not cover arbitrary new interval means or interval maxima. An exact query outside that procedure is a remaining procedure requirement; it is not automatically an information impossibility.

V1 observations do not establish facts about an unrelated V2. If V2 is separately stipulated to obey the same range and Lipschitz laws but no relation to V1, the constant functions zero and one are both compatible, so V1 gives no narrower range for a V2 mean. Without even those V2 laws, their bounds must not be imported either. A genuine relation or new V2 evidence can change that conclusion.

## 8. Prospective evidence, costs, and post-freeze work

### 8.1 What was actually separated

An AI author chose the three native briefs without seeing the proposed method or choosing a visual encoding. The parent froze the method before reading those briefs. One AI designer received B1/B2 and another received B3. A separate recipient received only each public brief and its frozen PNG. B2 and B3 questions were then supplied one at a time. The native author had prepared the key before the figures and later graded the actual answer files against it.

The source author, designers, recipients and mathematical reviewer are separate AI roles. Their file restrictions were procedural; they used the same filesystem. This is not an independent human study or a security-isolated experiment. The final theorem in §2 was developed and repaired alongside the trials; it was not retroactively placed in the frozen instructions.

The producer records disclose the decisive additional work. B1 required a native forced-work search and a schedule-search heuristic, followed by direct verification. B2 required native minimum selection and affine sensitivity inequalities. B3 required the envelope theorem and integration, then the choice to plot an uncertainty band. These contributions are recorded rather than described as automatic outputs of the generic method. The proofs and display mappings allow another person to reproduce them, but the examples do not establish that the method always obtains the needed contributions.

### 8.2 Original sessions

The independent grader found all **15 original requested answers** natively correct, with correct source and witness scope. There are 13 resource ledgers because B1's three requests form one session; B2 and B3 each have six separate questions.

| Brief | Frozen surface | Recorded original reader work | Evidence boundary |
|---|---|---|---|
| B1 | 1,089 visible characters; 104 primitives; minimum declared font size 14 px | 86 retrievals and 77 scalar operations across the three requests; limits 120 and 80 | The figure prints a 76-operation procedure. The recipient charged an additional division. Both fit the brief, but the observed ledger is 77. |
| B2 | 1,456 characters; 170 primitives; minimum font size 15 px | Across the six questions, at most 33 retrievals and 12 scalar operations per recorded answer; limits 40 and 30 | The 33-retrieval answer also checked a supplied comparison run. It does not instantiate the figure's shorter 30-retrieval procedure. |
| B3 | 2,308 characters; 158 primitives; minimum font size 14 px | At most 17 retrievals and 24 scalar operations per recorded answer; limits 24 and 24 | The interpolation challenge reaches the operation allowance exactly. |

Every initial surface is 1280×900 pixels and has fewer than 6,000 visible characters. The table reports each designer's structural primitive count and declared font size. Those measurements alone do not resolve B3's originally unspecified physical units (§8.8), and they are not a human legibility measurement.

The B2 reader retained the original tuple when evaluating a cost change, used a distinct name for a cheaper comparison run, and used another distinct name for the e15 replacement after deletion of e14. It subsequently returned to the original A1 tuple correctly. The B3 reader distinguished a sharp mean guarantee, a known sampled value, a genuinely ambiguous exact threshold, and an unsupported interpolation claim. For an unrelated V2 with only the range/Lipschitz assumptions, it used constant-zero and constant-one functions to prove that error below 1/2 could not be guaranteed.

The recorded counts reconstruct explicit procedures. They are not instrumented traces of every internal AI operation, physical visual search, eye movement, or memory access. AI elapsed times are retained in the answer files; they do not establish the human targets of 60 or 180 seconds.

### 8.3 Source changes and stopping

Five later audits were separate sessions, outside the original six-question caps. All five native conclusions and scope decisions passed independent grading.

| Audit | Result | What it establishes |
|---|---|---|
| Change B1 J6 work from 2 to 1 | The original schedule overserves J6; a new lower bound and explicit schedule prove least speed 2 | Source changes can invalidate both parts of the old certificate. The fresh proof used 65 retrievals/98 operations, exceeding the old operation allowance. |
| Announce an additional B1 job without its data | Stop pending release, deadline and work; give native alternatives with different requirements | Missing native data are distinguished from a missing visual arrangement. The old S1 conclusion retains its scope. |
| Reuse B2 IDs in A2 without transition fields | Validity and optimality in A2 remain undetermined | Equal labels across versions do not supply a relation between their native transition tables. |
| Ask whether B3's maximum is at most 3/5 | Undetermined, using attainable values on opposite sides of 3/5 | The existing maximum procedure suffices; the uncertainty is in source evidence. |
| Correct B3's Lipschitz bound from 1 to 2 | The old procedure stops at the changed law; a fresh two-function argument proves the old whole-mean tolerance impossible | The fresh proof used 38 retrievals/51 scalar checks and is not represented as an original-budget success. |

In the last audit, let D be distance to the nearest observed position. The functions `L-D` and `U+D` match all samples, are 2-Lipschitz, and remain in `[0,1]`. Since the mean of D is `1/32`, their means are `1799/4096` and `2297/4096`. The resulting lower bound `249/4096>1/25` is sufficient to prove impossibility. The recipient did not claim it was the exact optimum. The separate corrected-model construction below obtains the sharp value.

### 8.4 Equal-permission comparisons

| Approach | What is priced or observed | Conclusion |
|---|---|---|
| Direct B1 native reasoning | 23 candidate release/deadline intervals, explicit work sums, a schedule search and direct certificate checks | The revealing interval is native mathematical work. The reader's elementary certificate does not require knowing the search heuristic. |
| Direct B2 native reasoning | 3,601 enumerated prefixes, 18,000 transition-record tests, 1,029 accepted runs, and 15,435 sensitivity constraints | These are maker computations before later questions, not reader inspections. |
| Direct B3 approximation | A midpoint sample estimates a cell mean within 1/32; eight values, seven additions and one division give whole estimate 1/2 | The native error proof must be supplied or taught; it is not a free integration operation. |
| Prepared alternatives | Concrete table/formula surfaces receive the same source information and precomputation, including B2 sensitivity and B3 sharp bounds | They support the same initial exact numerical procedures. No operation-count advantage of the chosen geometry is established. |
| Literal finite-relation defaults | B2's full relation has 19,551 value cells and 41,106 cell characters. Full schedule/function witness relations for B1/B3 are not finite lists. | These particular defaults fail; the compact delivered certificates still work. This is not a native impossibility. |
| General fair certified search | No fresh fair-certificate-search experiment was instantiated for diagram discovery in these three trials | Its prior eventual-discovery theorem remains available. No runtime ranking against these designs is established. |

One frozen B3 comparison row calls a prepared exact integrator “fair certified envelope computation.” That wording is corrected in `post-freeze-audit-addendum.md`: the supplied integrator is a deterministic certified calculation, not fair enumeration of proofs or designs.

The B1/B2 designer recorded 1,015.94 seconds of preparation wall time. B3's full design start was not recorded; its final exact-check and rendering times were approximately 1.4 and 0.3 seconds, respectively. Those machine timings omit the mathematical discovery work and cannot substitute for its cost. Neither the briefs nor the experiment imposed a numerical maker-preparation deadline. Token, monetary and overall research/administration costs were not metered. They are missing measurements, not zero costs.

### 8.5 A concrete extension for interval maxima

The initial B3 procedure left arbitrary interval maxima unsupported. A separate post-freeze construction supplies an exact procedure and a formal scalar/retrieval bound for that atomic predicate. It does not retroactively change the initial trial or establish complete-session or human performance.

Scale to `t=64x` and `g(t)=64f(t/64)`. The two envelopes have 23 common affine segments. Each is of the form `t+c` or `c-t` on a segment. A visible balanced tree locates the segment of each rational endpoint with at most five comparisons. Formula cells below each leaf give the two endpoint values. A triangular matrix gives the maximum lower and upper envelope values at the intervening knots.

An affine function attains its maximum on a segment at an endpoint. Thus the exact lowest and highest possible interval maxima are the maxima of three lower candidates and three upper candidates: the two endpoint values and the internal-knot maximum. The whole lower and upper envelopes attain these extremes. The reader can compare those six candidates directly with `64q`; no function search or exact integration is hidden in a step.

The proposed procedure uses at most 24 scalar/fact retrievals and 23 scalar operations. It also uses at most three explicitly drawn route traces, or at most eight straight routing legs. Charging each trace to a single combined operation budget gives 26 operations; charging each leg gives 31. This is an explicit locating capability and cost, not an assertion that an arbitrary matrix lookup is free.

The same post-freeze work constructs a separate arbitrary-mean worksheet. For scaled envelopes define `P'=L+U`, `R'=U-L`, and `P(0)=R(0)=0`. Their primitives are exact piecewise quadratics. For `alpha=64a`, `beta=64b`, put

\[
A=P(\beta)-P(\alpha),\quad B=R(\beta)-R(\alpha),
\quad D=128(\beta-\alpha).
\]

The exact optimal mean estimate is `A/D` and its sharp error radius is `B/D`. The supplied worksheet uses at most 30 scalar operations for those outputs or 33 for exact threshold classification, plus separately counted routing. These are sufficient costs, not necessity results. They exceed the original 24-operation allowance.

Each extension is a separate one-surface alternative. The maximum worksheet does not also supply every initial mean task. Combining it with another surface violates the original one-surface limit. No full revised B3 closure follows from these individual constructions.

A fresh recipient then received only the public B3 brief and the frozen maximum worksheet. The independently chosen query was whether the maximum on `[7/12,13/20]` is at most `17/32`. The reader correctly obtained scaled endpoint leaves 13 and 15, lower/upper endpoint pairs `(92/3,100/3)` and `(138/5,162/5)`, and the internal-knot pair `(29,35)`. The scaled threshold is 34. Every lower candidate is at most 34, while the upper candidate 35 exceeds it, so compatible functions disagree.

**That fresh handoff failed its resource test.** After query disclosure the recipient read all 46 leaf formulas, reconstructed 40 scalar operations/comparisons, and disclosed additional alignment rechecks whose exact count was not recorded. The correct answer therefore does not establish practical completion within 24/24. Conversely, this deviation does not refute the existence of the designer's explicitly stated lower-cost strategy. These are different claims. The failed record is retained and is not replaced by a hypothetical compliant reading.

Independent grading verified the selected formulas and table pair against a separate exact native calculation. The sharp attainable interval-maximum range is `[23/48,35/64]`, which crosses `17/32`. The recorded post-tree route count remains unverified. The 272-second query-to-audit interval is not an exact answer-completion time: a separate after-conclusion timestamp was recorded, but the instant at which the answer became settled was not. These are AI interaction times, not human performance measurements. The complete grading and reproducible ledger checks are in `grading-extension.md` and `private/extension_response_checks.py`.

### 8.6 Completing the corrected-model qualified figure

The corrected Lipschitz-2 case was separately handed to the B1/B2 designer, who did not inspect the B3 designs or recipient answers. This was post-source-change application work, not an additional original blinded trial. The same eight observations and closed sensor are retained.

For this model use the exact envelopes

\[
L_2(x)=\max\left(0,\max_i(y_i-2|x-x_i|)\right),\qquad
U_2(x)=\min\left(1,\min_i(y_i+2|x-x_i|)\right).
\]

They are compatible functions and attain the whole-mean endpoints. Range clipping is inactive for this data. On an interior gap of length `h=1/8` with endpoint difference of magnitude `d=1/32`, the integral half-width is

\[
\frac{2h^2-d^2/2}{4}=\frac{63}{8192}.
\]

The two exterior lengths `1/16` contribute `2×(2(1/16)^2/2)=64/8192` in total. Adding the seven interior contributions gives

\[
\mu(f)\in[3591/8192,\;4601/8192],\qquad
m=1/2,\quad\varepsilon_*=505/8192.
\]

The identical-observation argument proves that no method can guarantee a smaller worst-case error. Since `505/8192>1/25`, the original whole-mean requirement is impossible under the corrected model and fixed evidence. The qualified figure delivers the sharp attainable estimate and interval. It also retains a useful positive cell capability: each midpoint sample estimates its cell mean within `2/32=1/16`, meeting the original cell tolerance.

This sharp result strengthens the recipient's earlier sufficient lower bound; it does not rewrite that earlier answer as having established the exact optimum. No additional observation or actual-function formula has been obtained.

### 8.7 Further repair: a combined 24-operation construction

The remaining B3 gap was pursued after the first extension failed its reader test. A further algebraic construction supplies a strict interval-mean classifier using at most 24 scalar arithmetic operations/comparisons. A single combined surface also supplies the required nine estimates, point bounds, equality/threshold tests and arbitrary-interval maximum bounds. This is later repair work, with all earlier figures and the failed trial preserved.

Work directly in the original `x` coordinate. Define

\[
P(x)=\int_0^x(L+U),\qquad R(x)=\int_0^x(U-L).
\]

On each of the 23 common envelope segments, one derivative is constant and the other is affine with slope `+2` or `-2`. Completing the square gives one unsigned affine raw term and one unsigned squared raw term. Both are evaluated in three operations: `u=kx`, `d=x-c`, `v=d*d`. A taught terminal identifier specifies their assignment to `p,r` and a precomputed controller supplies the signs. The two segments adjoining an observation have equal integration constants; only the sign of their squared `R` term changes. This reduces 23 segment indices to 15 coefficient/constant groups.

For endpoints `a,b`, write

\[
P(a)=s_a p_a+C^P_i,\quad P(b)=s_b p_b+C^P_j,
\qquad
R(a)=t_a r_a+C^R_i,\quad R(b)=t_b r_b+C^R_j,
\]

where each sign is `+1` or `-1`, specified by the terminal type. Put `delta=b-a`, `T=2q delta`, and let `Delta P=C^P_j-C^P_i`, `Delta R=C^R_j-C^R_i`. The controller computes

\[
H=p_b-s_b s_a p_a,\quad E=H-s_bT,\quad
F=r_b-t_b t_a r_a.
\]

The printed pair constants are

\[
K_0=-s_b\Delta P,\quad
K_L=s_b(-\Delta P+\Delta R),\quad
K_U=s_b(-\Delta P-\Delta R).
\]

The midpoint residual is `Z=P(b)-P(a)-T=s_b E+Delta P`. First test whether `Z>0`. If so, the upper mean exceeds `q`, and only the lower mean needs testing: return ALL when it also exceeds `q`, otherwise SPLIT. If `Z<=0`, the lower mean does not exceed `q`, and only the upper mean needs testing: return NONE when it also does not exceed `q`, otherwise SPLIT. The signed tests against `K_0,K_L,K_U` implement those conditions using the controller's printed comparison directions. Both bounds are attained by whole compatible functions, so the three judgments are exact, including equality at either endpoint.

An asymmetric endpoint locator saves one comparison. First test `b<11/16`. If true, both endpoints use a 16-segment tree with depth four. Otherwise test `a<11/16`; the endpoints then use the appropriate 16- or 7-segment tree, the latter having depth at most three. The worst counts are `1+4+4=9`, `2+4+3=9`, and `2+3+3=8`. At every knot, equality follows the right branch. This is a drawn finite controller, not an unspecified search counted as one operation.

| Work in the strict-mean procedure | Maximum scalar count |
|---|---:|
| Locate both endpoints | 9 |
| Two raw terms at each endpoint | 6 |
| `delta=b-a`, `Q=q delta`, `T=Q+Q` | 3 |
| Form `H,E,F` | 3 |
| Midpoint comparison | 1 |
| Form and compare the selected envelope residual | 2 |
| **Total** | **24** |

The implemented retrieval bound is 18 data fields plus six individually charged operator fields. The data are the three query scalars, at most eight distinct cutoff values, two terminal identifiers, at most three additional raw coefficients, and two pair constants. Observation-side square centers reuse retained interval-bracket endpoints; transition-side formulas reuse the single coefficient `3/32`. Every reuse is an explicit within-answer memory premise, not a reread that is silently erased. Operator selection is read from the prepared controller rather than performed through uncharged comparisons of numerical signs.

The maximum procedure uses a fourth pair table for the extreme envelope values between the two endpoint groups. It checks the endpoint bounds, this internal pair, and any observed sample peak lying in a partially included endpoint group. Those candidates suffice because the envelopes are affine between their knots; the observation-side lower envelope has its only internal maximum at the observed sample, and the corresponding upper envelope has an internal minimum there. The complete proof in `designer_two_combined/independent-review.md` gives at most 24 scalar operations and 18 retrieved data fields.

Independent exact replay checked 12,075 mean classifications and 12,075 maximum classifications over 2,415 interval families, including threshold equalities. An earlier independent algebra check covered 27,825 classifications. These finite checks supplement the universal piecewise-function proof.

These bounds apply **after prospective teaching**, to typed, legal V1 requests with the given rational inputs and an already established V1 source scope. Teaching covers the four terminal syntaxes, controller/addressing rules, 30 row/column address associations, two unit calibrations and bracket/value retention. It does not preload query-dependent table values or operator fields. Each printed numerator denotes one rational under its panel's displayed denominator; performing a fresh division instead is an additional operation. New source evidence, legality checks, rereads, sign comparisons, or extra native scope facts used after disclosure must be charged. Following the actual drawn routes is additional locating work, not a measured human-time result.

The universal arithmetic counts use the brief's rational-scalar operation model. The brief does not bound the digit length of a later rational query or assign bit-operation and working-memory costs to its calculator. The 24-operation theorem therefore supplies no constant physical running-time or memory bound over rationals of unbounded length. The recorded trial has particular finite inputs; its calculator execution can be audited without claiming a hardware guarantee for every rational literal.

The first combined image had colliding coefficient and controller text despite passing numerical SVG-element and character checks. Independent raster inspection found those defects; the layout was repaired and text-bound intersections were checked. This physical failure and the root's layout assistance are recorded. Native arithmetic correctness alone did not establish a usable handoff.

### 8.8 An independently identified resource-definition gap

The combined repair exposed a specification gap in the original B3 display budget. Its author had not defined whether the 500-primitive cap counted SVG parent text elements, independently positioned text spans, text fields or drawing calls. Nor had the author selected a measurement procedure for “text at least 14 pixels high.” The author confirmed these omissions without inspecting the new repair or its counts; `resource-unit-clarification.md` preserves that finding.

These distinctions are material. A source count of SVG elements is not the same count as independently positioned text fields. A scalable font's `font-size` scales its EM unit; it does not certify every glyph's painted height. The technical distinction is documented by [CSS Fonts 3](https://www.w3.org/TR/css-fonts-3/#font-size-prop) and [SVG 2 text positioning](https://www.w3.org/TR/SVG2/text.html#TextElement). Neither specification selects a counting rule for this task's custom cap.

Consequently, earlier reported primitive counts and font sizes are the stated structural measurements, not proof of every possible reading of the original wording. The exact pixel/character limits and the separately stated query arithmetic/retrieval limits remain fixed. A prospective choice of physical measurement is a new resource clarification; it cannot be called the original precommitted convention. Regrouping several values under one XML element never makes those values one reader retrieval.

The author subsequently chose a prospective measure without seeing the repair, its backend, method or counts. It charges each separately placed text field or rendered line and each normalized geometric segment; a continuous ordinary text string has one placement, while independent positioning arrays do not receive a batching discount. The numerical cap remains 500. For typography it requires a minimum effective nominal EM scale of 14 pixels, including all subsequent transforms. This is a measure of declared layout and type scale, not a human legibility result. The complete rule and its independent freeze are in `resource-units-prospective.md` and its companion manifest.

The first combined candidate fails this independently clarified 500-unit rule: it has 755 separately placed text fields before any geometry is charged. Its reported 492 SVG elements therefore do not establish compliance. That candidate was sealed before the designer received the new rule; the rule had already been chosen by its author. This chronology is recorded without changing the old seal. The failure identifies a limit of that implementation, not an impossibility of the native task or an excuse to remove the cap.

A further rendering repair preserves the numerical tables and mathematical reader. It uses ordinary monospaced row strings, visible column headers and row guides, and removes redundant junction dots. The resulting single 1280-by-900 surface has 5,523 Unicode characters, including padding spaces, and 474 normalized units: 214 text placements, 218 straight segments and 42 half-ellipse arcs. Its minimum effective nominal EM scale is 14 pixels without text compression. The independent reviewer reconstructed all 480 addressed cells, matched all 600 exact scalar values and checked the actual PNG's column and controller alignment. A maximum pair still costs two scalar reads; six executed mean operator fields still cost six reads. Changing text placement does not erase reader work.

The complete repair and its review are preserved in `designer_two_resource_repair/`. Its 33-file seal was made at 20:37:23 UTC on 6 December 2026; the final PNG's SHA256 is `fcfa6d15d6cbe80e6f7b6e9bb86f0ab962b1369e6cc43cab3f5bb0a564fb37cc`. The byte-identical mathematical reader retains the conditional 24-operation/24-retrieval mean bound and 24-operation/18-retrieval maximum bound. This is compliance under an independently clarified prospective resource rule, not retroactive success under a silently assumed original convention. All earlier versions and failures remain sealed.

### 8.9 A fresh recipient after the physical repair

The native author chose and froze six new questions before seeing the combined repair, its method or its counts. The author's prior involvement with the original and first extension trials is disclosed. A fresh recipient received only the original public B3 brief, the single final PNG, an administrative protocol and a fixed scalar calculator interface. No mathematical explanation from the designer's separate proof, code or transcript was supplied. This is a later prospective AI handoff, not a new originally blind brief or a human study.

Before disclosing the PNG, the parent froze its hash together with the protocol, calculator source, independently clarified physical rule and all question/key anchors. The calculator accepts exactly one named arithmetic or Boolean comparison operation on two literal rationals, supplies no B3 data and accepts no program or expression. It logs every invocation. Its Python implementation and the common filesystem are disclosed; access restrictions are procedural. Calculator presses do not measure perception, retrieval or mental arithmetic, so those require separate ledgers.

The recipient read the public brief and protocol at 20:33:51 UTC, then inspected the PNG twice between 20:41:14 and 20:42:50 UTC, before receiving any question. It reported no missing visible teaching. It disclosed one mental subtraction and possible uncounted rational-to-decimal conversion work while interpreting an unasked example. Consequently, preparation is not reported as fully compliant with the calculator-only instruction. Incidental exposure to coefficients and table entries is listed, and a later use of such a field is still charged. The teaching record is `repair_recipient/preparation.md`.

Questions were disclosed one at a time, without correctness feedback between answers. The actual limit was 24 retrievals and 24 scalar operations per answer. A resource stop retains that meaning; it does not become a native claim that compatible functions disagree. All earlier successful answers, resource failures and physical-layout failures remain in the record.

Mental arithmetic is permitted by the original B3 brief. The calculator-only instruction is an additional prospective instrumentation rule. Breaching that instruction does not itself violate the native source/access permissions, but every identified mental operation still belongs in the scalar total, and uncertain conversion work cannot be silently assigned zero cost.

The completed independent grading is as follows. Q4–Q6 supply no native classification; the grader's exact answers are not credited to the recipient.

| Question | Native outcome actually reached | Recorded retrievals / 24 | Logged calculator operations | Additional identified work |
|---|---|---:|---:|---|
| Q1, unsampled point threshold | Correct universal TRUE | 15 | 9 | 2 mental scalar acts |
| Q2, cell estimate | Correct `15/32 ± 1/32`, meeting tolerance `1/16` | 16 | 1 | None identified |
| Q3, unrelated V2 mean estimate | Correct information-based stop | 22 | 3 | 3 mental scalar acts |
| Q4, arbitrary-interval strict mean | Unanswered after overrun | **28** | 15 | 9 identified acts; further conversion work uncertain |
| Q5, whole-mean strict threshold | Unanswered after overrun | **25** | 12 | 2 identified acts; further work uncertain |
| Q6, arbitrary-interval maximum | Unanswered after overrun | **69** | 13 | 6 mental scalar acts and 1 symbolic comparison; further work uncertain |

All 53 logged scalar results replay exactly. Q1–Q3 are within their recorded numerical caps; that is not an independent measurement of every mental or perceptual action. The unfinished questions expose actual alignment checks, mistaken operator readings, remembered fields, repeated scans and late cap enforcement. Q6 alone has 49 additional addressing/scanning/recall attempts after the initial 20 reads. Mathematical correctness of the tables did not make this recipient's execution fit the promised mixed-session budget.

The frozen key establishes the answers the unfinished procedures would need to reach. In Q4 the queried strict threshold equals the attained upper interval-mean endpoint, `49183/84480`, so the predicate is false for every compatible function. In Q5 the threshold equals the attained whole-mean lower endpoint, `1927/4096`, so the strict predicate is undetermined. In Q6 the non-strict maximum threshold equals the attained upper maximum, `33/64`, so the predicate is true for every compatible function. These equality cases are verified independently in `verify_repair_responses.py`; they are not inferred from a merely conservative error interval.

The 96-second PNG preparation period and per-question AI workflow timestamps are retained, without a human timing claim. Preparation attention was not fully counted. `grading-repair.md/.json` separate manual proof/stop judgments from mechanical native, hash and ledger checks. The read-only checker validates 74 hash references over 61 preserved inputs, recomputes exact native bounds, reconciles all 53 calculator operations and expands the actual retrieval ledgers. It changes no record and does not invoke the logging calculator.

### 8.10 Complete requests require source and question-type information

The independent `full-dispatch-audit.md` confirms that the 24/24 mean proof is a subroutine bound for an already identified, legal V1 mean-threshold input. The three charged query scalars do not themselves establish the source, predicate kind or input legality. A complete mixed session must add the actual native information and comparisons needed to select the procedure. There is no universally justified fixed extra charge without a prospectively specified request syntax and default rules.

The information is mathematically consequential. For the identical triple `(a,b,q)=(0,1,2)`, the V1 whole-mean predicate `>q` is false for every compatible function, whereas the maximum predicate `<=q` is true for every compatible function. For source scope, the V1 samples and Lipschitz inequality give `f(x)>=7/16-1/16=3/8` everywhere, hence whole mean greater than `1/4`. An unrelated unobserved V2 permits constant zero and constant one, so those same mean parameters no longer justify the V1 conclusion.

For a specified interface, straightforward composition adds one read for a taught compound constructor, two for separate source and question-kind identifiers, or three if a separate scope fact is also read. The resulting sufficient retrieval bounds are 25, 26 or 27 before other extra checks. These are format-dependent upper bounds for this composition, not lower bounds against a redesigned procedure. A particular body execution may use fewer than 24 reads. An arbitrary new V2 law also requires interpretation of its actual content; a one-bit presence flag does not supply that interpretation.

The exact accounting is `full_reads = body_reads + additional_dispatch_reads + extra_reads`, excluding only actual retained-value reuse. The corresponding arithmetic/comparison ledger is also additive. Administrative file paths or trial numbers are charged only if they supply task-relevant native information. A new complete-session 24/24 guarantee is not established by the existing body theorem.

### 8.11 A later native purpose decision before drawing

A fourth independently authored brief makes the purpose unresolved before design. Its constructed finite probability model has independent bits `U,E_X,E_Y`, with probabilities of one equal to `1/2,1/4,1/4`. Ordinary operation defines `X=U xor E_X`, `Y=U xor E_Y`, and `Z=X Y`. The separately defined forcing operation replaces only the assignment for `X`, retaining the joint law of the three native random bits. Observation instead conditions on an event. These are stipulated native rules, not empirical causal claims.

The public brief leaves two worthwhile uses open: infer the unobserved `U` after readings, or quantify the gate probability before readings under the available forcing choices. It independently fixes a single 1000-by-700 surface, 2,200 characters, effective nominal EM at least 16 pixels, and 40 retrieved fields/32 scalar or Boolean operations per answer. No separate primitive cap is supplied. The author had earlier trial experience; this is later AI work, not a first blind or human preference study.

Before selecting a backend or making a diagram, the designer asked which of those native decisions the aid should support. The author then selected prospective control: report `P(Z=1)` under ordinary operation, forcing zero and forcing one, and the signed changes from ordinary operation. The answer fixes the choice before any readings and supplies no utility function. The source was frozen at 20:56:17 UTC and the native preference at 21:00:25 UTC, before graphical construction. This was a newly made native choice, not a secretly fixed preference or a selection among already successful sketches. The exact exchange and hashes are retained in `designer_four/` and the author records.

The mathematical derivation is complete and elementary. Under ordinary operation, `Z=1` exactly for latent triples `(0,1,1)` and `(1,0,0)`, giving

\[
P(Z=1)=\frac12\frac14\frac14+\frac12\frac34\frac34=\frac5{16}.
\]

Forcing zero makes `Z=0`. Forcing one gives `Z=Y`, whose probability of one is `1/2`. The signed changes are therefore `-5/16` and `+3/16`.

| Native regime | Gate-opening probability | Change from ordinary operation |
|---|---:|---:|
| Ordinary | `5/16` | `0` |
| Force `X=0` | `0` | `-5/16` |
| Force `X=1` | `1/2` | `+3/16` |

The fixed finite native answer relation fits the original display allowance. The designer therefore retains the faithful prepared table as a strong alternative and derives a competing calibrated probability display from those same exact rows. Row identity names the regime; a common zero-to-one scale and an ordinary-operation reference line express the native probability comparisons. Exact rational labels avoid inferring exact values from raster position. The visible scope text distinguishes conditioning, forcing and changed laws. No learned causal-inference theory is assumed: the source replacement rule gives the semantics.

The distinction is material: ordinary `P(Z=1 given X=1)=(5/16)/(1/2)=5/8`, whereas the prospective probability after forcing `X=1` is `1/2`. The selected purpose warrants the latter. Native clarification therefore resolves a real difference in the requested answer before a renderer is selected; it does not ask the author which picture to prefer.

The exact checker enumerates all 24 regime/latent-state cases and all 31 nonempty subsets of the five commissioned outputs. Complete source, primary/default/ablation surfaces, proof, construction costs and prospective handoff records are preserved in `designer_four/`. This example establishes one completed native preference acquisition. It does not prove that a fixed menu elicits every possible mathematical interest, and it supplies no human reading or causal geometric-advantage result.

Independent review accepted the primary 1000-by-700 PNG with 884 characters and minimum effective nominal EM 16. The full finite-interface successful-answer bound is 29 reads/31 operations, with an exact maximum of 29/22 over the 31 subsets. Scope validation occurs before arithmetic; its sufficient stop bound is 32 reads/29 comparisons. The checker covers 496 context/subset cases and 636 unsupported-descriptor insertions. These counts include source, timing, conditioning, exact quantity-constructor and repeated regime identifiers. They do not bound arbitrary prose interpretation or a fresh inference about a new law.

The first 20/17 answer count omitted constructor/header and repeated-regime charges. An intermediate 17/12 stop count omitted a late unsupported descriptor's preceding work. Both were rejected and corrected before sealing; neither is presented as initial success. The prepared table has the same native facts and formal answer costs. The 13-operation fresh arithmetic reconstruction begins after the native event rewriting is supplied; its logical derivation is additional work. The maker's 67 enumerated arithmetic/Boolean operations are likewise a partial instrumented count, with source reading, control, reasoning and graphic authoring disclosed separately.

The 28-file figure seal was made at 21:28:09 UTC, before the fresh recipient saw its PNG or either question. Primary PNG SHA256 is `0a2403c6a9a7abb1b0d1d2afbc67edcbe4868c3ec3c7ee245c3590cc97b5d0fb`. A live-agent inventory incidentally exposed the recipient's pre-PNG public-source preparation status to the designer before sealing; it exposed no held-out question or derived answer and caused no change to the figure or procedure. The disclosure was added to the provenance record before the seal. The independently reviewed mathematical content, primary PNG and checker remained unchanged.

The reviewed proof and sealed proof differ by exactly one administrative phrase replacement and one disclosure paragraph, adding 444 bytes. Reversing those two changes recovers the independently recorded reviewed SHA256 exactly. The complete byte-level reconstruction is in `designer_four-post-review-provenance.md/.json` and the aggregate verifier; it is not an assertion that two different file hashes are identical.

A fresh recipient read the source and selected purpose, learned from the single frozen PNG, then received the two precommitted prompts separately, without correctness feedback. Original permission for mental arithmetic was retained. Its completed results are:

| Later B4 request | Actual result | Recorded reads / 40 | Recorded operations / 32 |
|---|---|---:|---:|
| Selected forcing use | Under force `X=1`, read probability `1/2` and signed change `+3/16` from the same F1 row | 31 | 8 comparisons |
| Observation-scope challenge | Reject the transfer from forcing; perform a separately identified native calculation giving `P(Z=1 given X=1)=5/8` | 39 | 25 |

Independent native grading finds both answers correct. Q1 retrieves prepared quantities; it is not a self-originated conjecture or a new arithmetic prediction. Q2 demonstrates the boundary and then completes additional native mathematics within its reported caps. Its fresh calculation, extra recalls and repeated checks are charged; it is not credited to a diagnostic procedure supplied on the control figure. The source fixes the conditional probability, so the recipient correctly avoids calling this native information insufficiency.

There was no calculator use. The read and operation counts are the recipient's preserved self-reports, reconciled with its tables and graded separately from native correctness; they do not instrument all cognition. Preparation, timing and the two complete records are in `reader_four/`, with independent grading in `grading-B4.md/.json`. This is useful later AI evidence for one native purpose choice and one subsequent scope change, not a proof of general purpose elicitation or human performance.

### 8.12 A complete maximum branch and an exact limit of one mean repair

A final adaptive attempt supplies another finished one-surface figure in `final_b3_reader_investigation/`. Its explicit request has five fields: source, kind, `a`, `b`, and `q`; kind is MEAN or MAX, with the native legal promise `0<=a<b<=1`. Source and kind each cost one retrieval and one identifier comparison. A source mismatch gives a procedure-scope stop, not a statement that the new source is natively undetermined. This interface was chosen by the designer after the failed trial; it was not independently authored or precommitted. The recorded proof/code's phrases “independently declared/stated” overstate that provenance. `final-b3-interface-provenance-addendum.md` corrects them while preserving the recorded files. The result is conditional on the explicit later interface; it establishes no zero-cost interpretation of arbitrary original prose or every B3 question kind.

The maximum reduction removes genuinely redundant work. In an observation group, `L(x)=y-|x-c|` and `U(x)=y+|x-c|`. If a partial endpoint group includes its sample center, `y` dominates its lower endpoint value: the new reader uses `y` and omits that endpoint subtraction and candidate. In a transition group, the envelopes are affine. Group-boundary values are already included in the middle-table extrema. Thus distinct endpoint groups need at most three lower and three upper candidates. When both endpoints have one group, the middle-table diagonal is omitted; at most three lower and two upper candidates suffice.

Each candidate comparison is charged separately. Including complete source/kind processing, the maximum bound is

\[
2+9+1+6+6=24
\]

operations: two header comparisons, nine locating comparisons, one group-identity test, at most six endpoint calculations and six candidate tests. Its retrieval bound is

\[
2+3+8+2+3+2=20:
\]

two headers, three scalar query values, eight retained cutoffs, two terminal identifiers, three new coefficients/radius values and two separately read middle-table scalars. The exact checker exhibits one trace attaining both bounds. The compatible complete functions `L` and `U` still supply the native ALL/NONE/SPLIT witnesses; no combination of unrelated point values is asserted to be the actual function.

The new PNG explicitly prints MAX at 20 reads/24 operations and the retained mean procedure at **26/26**, exceeding 24/24 after source and kind are added. It has 475 normalized drawing units, 5,807 visible Unicode characters including padding, a 1280-by-900 viewport and minimum effective nominal EM 14 under the same prospective physical rule. Its navigation inventory additionally allows at most 16 diagram-navigation actions and 13 other control selections. Those are declared route units, not eye movements or seconds. Teaching, retained addresses, paper/calculator use and every actual reread remain separately charged. The worst formal maximum trace has no operation slack. No new recipient trial or human-performance result is claimed; the earlier failed traces remain unchanged.

The mean investigation also derives shorter fixed circuits after identifying both endpoint segments. The 276 possible ordered pairs of the 23 segments have the following residual costs:

| Endpoint-pair case | Number of pairs | Fixed operations after location |
|---|---:|---:|
| Same affine segment | 23 | 7 |
| Cross one sample center within one group | 8 | 11 |
| Different observation groups with equal linear coefficient | 12 | 12 |
| Two transition groups | 21 | 13 |
| Different observation coefficients, or mixed pair with unit observation coefficient | 128 | 14 |
| Mixed transition/nonunit observation coefficient | 84 | 15 |

For this strategy class, a complete 24-operation procedure leaves 22 operations after the two header comparisons. A pair with fixed residual cost `c` must therefore be identified at binary-tree depth at most `22-c`. Distinct pairs need distinct terminal histories. The exact weighted sum is

\[
\sum_{\text{pairs}}2^{c-22}
=\frac{39767}{32768}>1,
\]

contradicting the binary prefix-tree bound. Even the three hardest rows alone give `613/512>1`. Consequently no binary locator followed by these fixed circuits fits 24 complete operations, even if circuit selection and retrieval are granted free. This route needs at least 25 complete operations; attainment at 25 is not proved. This does not bound shorter circuits, threshold-dependent early answers, interleaved location/arithmetic, or other permitted strategies.

Complete code checks 12,075 maximum cases, 12,075 mean cases and 1,380 fixed-circuit classifications, including attained equality thresholds. `final-B3-complete-reader-attempt.md` gives the universal native argument, exact cost tables, complete interface, assistance and failed routes. The new maximum branch is a useful positive conditional construction. An arbitrary-mean procedure meeting both original 24-count caps remains unproved.

## 9. Completed relative results and the remaining general obligation

The theorem in §2 applies to independently specified finite native questions over arbitrary subjects. Once its generated native decisions, witness extractions, and actual display/reading checks are supplied, the remaining graphical step is fully specified. That is a checkable positive coverage result. The formal theorem was audited in parallel with the trials; the designers used the frozen working method, not this later integrated manuscript.

This is a completed sufficient, resource-parameterized result. It does not need to find the cheapest diagram, decide every smaller budget, or classify every alternative implementation. Its premises concern an independently meaningful native question interface and explicit native truth/witness obligations, and its construction supplies the graphical step and costs. Failure to meet its sufficient bound leaves that application unresolved under the smaller budget; it does not invalidate the theorem or establish native infeasibility. The following counterexamples exclude only that stronger inference.

Its resource boundary is only sufficient. Consider the native subject `Z={0,1}^m`, with no constraints between its coordinates. Independently permit a maker to seal `m` labeled coordinate positions and a reader to write its later assignment on paper. A later request gives `K` coordinate requirements and asks for one satisfying assignment. The full truth-tuple grid has `2^m` rows. With an indexed workspace, the reader instead initializes `m` coordinates, checks each requirement for conflict, and assigns each unconstrained coordinate zero. This takes `O(m+K)` scalar steps, including outputting all `m` bits. The maker need not learn the later constraints. Thus the default's exponential size is not a lower bound arising from this native task under these permissions.

The product-factorization theorem in §2.6 repairs this example through a fully specified native test and renderer. It does not remove the general issue. For `m>=2`, let `R_even` be the Boolean tuples of even parity. For any nonempty proper coordinate subset `S`, choose `i` in `S` and `j` outside it. The zero tuple and the tuple with ones only at `i,j` both have even parity; splicing the latter on `S` into zero yields exactly one one. Thus no such subset satisfies (4). The factor construction retains one factor with `2^(m-1)` rows and `m 2^(m-1)` reply cells.

Yet this native task also admits `O(m+K)` construction under the same indexed-workspace permission. Check the `K` requirements for conflicts. If some coordinate is free, set every other free coordinate to zero and use the final one to make the total parity even. If none is free, test the prescribed parity. A fixed two-state step diagram displays the running parity: zero preserves the state and one exchanges it. All full tuple outputs still cost `m` coordinates. `factorization_check.py` verifies all 81 partial four-bit queries and the splice counterexample for every proper split.

The native residual construction in §2.7 handles this parity example. It too has an exact limit. Let all `n` bits of a word `x` arrive before the `n` bits of `y`, and ask whether `x=y`. Distinct `x,x'` have different residuals: the continuation `y=x` accepts one and rejects the other. Thus `2^n` execution configurations must remain distinguishable after the first word. The explicit layered construction prints `3·2^n+n−2` states. With the independently permitted writable memory, however, a fixed procedure stores `x` in `n` bit positions, compares successive `y_i` with stored `x_i`, and conjoins the results. At `n=8`, 256 middle-cut residuals and 774 explicit states coexist with an eight-data-bit alternative and fixed control. The full proved word cost and separate locating costs are in `final-program-closure-attempt.md`; its complete worksheet is supplied.

These examples do not refute a general design theory. They refute the inference that failure or explicit-state minimality of the supplied compilers classifies every permitted design as infeasible. Distinct native configurations do not each require a distinct printed node. For such a smaller-budget application, a new construction, a valid resource lower bound or an explicitly unresolved judgment is required. Deriving an ordinary native algorithm can be legitimate application mathematics: if an established compiler then supplies its marks, reading rules, identity handling and costs, no additional graphical invention is being demanded. The need for that algorithm alone therefore does not refute relative closure. The broader claim still needs an account of how the original native interest yields an adequate interface or procedure to which a proved compiler applies, with the actual construction and reading costs. A list of compilers does not establish that account.

Searching all finite permitted renderings and reader policies can restore eventual certified coverage, but that is the previously accepted search result. If it exceeds the independently fixed preparation budget, it has not explained whether a different practical interpretation is available. Calling a formula about unknown mark coordinates or an unimplemented visual primitive a native lemma does not remove the design work. By contrast, a native algorithm's operation bound may legitimately depend on a declared resource parameter or primitive-operation model. That dependence alone does not make its mathematical correctness or complexity a graphical premise; the fixed compiler must account for implementing the actual primitives.

An unsettled mathematical interest presents a second issue. The finite-question theorem assumes independently meaningful questions. A designer may acquire them through native choices or offer warranted alternatives, but no result here proves bounded or sufficient elicitation for every open interest. Defining the admitted purposes as whatever the renderer already handles would repeat the original gap.

Finally, formal read counts and successful AI recipients cannot establish what an unobserved human population notices, learns, or finishes in sixty seconds. The present briefs explicitly separate their time targets from their countable protocol limits. The cited criterion requires observations of people for claims about what people notice or learn. No such claim is made here; this conditional empirical requirement is distinct from the mathematical coverage question.

## 10. Completion judgment

For a fixed brief, close only the commissioned use for which there is a native correctness argument, a legal construction and reading procedure, joint-witness preservation where required, and resource accounting under the original permissions. A new source version or new query family can require new work without invalidating the earlier result.

The particular B3 mixed-session claim also remains limited: the earlier mean theorem proves a typed subroutine bound, and the fresh complete-request trial failed three exact questions. Neither the native truth of the tables nor compliance with the clarified physical cap closes that full 24/24 reader guarantee. The final maximum repair now supplies a complete 20-read/24-operation branch under its explicit five-field, two-kind legal interface, with a finished figure. The arbitrary-mean branch is still 26/26, and one attempted locate-first improvement is ruled out only within its precisely stated strategy class. Required estimates and specific successful readings remain valid; the broader complete-session procedure needs a new construction/proof or a separately agreed qualified resource contract.

For the general commission, the remaining obligation is specific: justify a route from the independently stated native interest and access conditions to an adequate native interface or procedure, then to a proved construction with explicit costs. The finite-question theorem settles that route for its declared native interface, and the factor, residual and affine constructions supply further proved routes; none is required to be optimal under every smaller budget. The broader remit also admits unbounded query families and unsettled interests for which adequacy of those interfaces has not been established. Remaining inputs may be native mathematical lemmas or algorithms, actual source/reader evidence, or independently meaningful preferences. An unexplained choice of graphical interpretation cannot be hidden in those inputs. B4 shows one warranted native clarification, without proving sufficiency of a finite menu for arbitrary open inquiry. This obligation is neither a total feasibility decision nor a demand for a universal speedup or universally smallest diagram.

No supplied theorem establishes that broader result. No supplied impossibility theorem excludes it. The general objective therefore remains open in this response. The completed constructions and tests are substantive results, but calling the attached request fully resolved would repeat the prior overclaim.

## 11. Evidence and reproducibility

The evidence archive supplies the complete original briefs, hidden keys released after the trials, frozen method and figures, native proofs, full source code, preparation and reader records, independent grading, source changes, failed attempts and later qualified constructions. The standalone HTML gallery embeds the actual PNGs and the prepared alternatives; it is a review document, not an extra surface used by a trial recipient.

Run the archive's complete verification from its extracted root:

```bash
python3 verify_all.py --output ../Q199-replay.json
```

The output file must not already exist. Use Python 3.12 without optimization and Pillow 13.0.0, as pinned in `requirements.txt`; the recorded Python version is 3.12.16. Installed Pillow metadata requires Python 3.11 or later, so the source's older syntax floor is not a claim about the complete runtime. Inkscape is optional for regenerating certain PNG/PDF exports; the finished files are supplied. The verifier runs the mutating B1/B2 generator in a temporary directory and uses read-only check modes for the other constructions. The four exact fonts and their licenses are bundled for the physical audit; its wrapper changes only temporary font path strings and checks the original sealed bytes before and after. All recorded designer seals are checked before and after replay, and exact native results are compared while excluding only newly measured execution durations.

An earlier expanded replay verified 78 frozen designer-file identities, reproduced the finite native results, checked the Lipschitz envelopes and changed-law optimum, and reproduced the original and changed-source native calculations. It also verified the first extension recipient's correct answer and failed numerical ledger. That historical snapshot predates the combined repairs, residual theorem and B4. The factorization checker covers all 255 nonempty three-bit relations and all 81 partial four-bit parity queries; the general theorem rests on the proof, not those finite tests.

The source-directory replay at that stage, recorded in `verification-final.json`, passed on 6 December 2026 from 21:52:44 to 21:53:00 UTC. It checked 200 frozen-manifest entries referring to 198 distinct file paths across 11 manifests, reproduced the native calculations and recorded recipient ledgers, and verified that every frozen input remained unchanged. All executed checker processes returned zero. This includes the failed B3 trials as correctly preserved failures; `PASS` does not reclassify them as successful readings. That snapshot preceded the affine construction and final maximum repair. The source-directory result does not itself assert archive relocation, which is checked separately below.

The expanded replay `verification-complete.json` passed from 22:38:02 to 22:38:27 UTC. It additionally replayed the fourth compiler and its complete scalar loops, the final 20/24 maximum and 26/26 mean procedures, the restricted mean-circuit obstruction and the new physical audit. It verified 17 later B3 file identities and the separately recorded proof hash, while all 198 original frozen paths still matched their 200 entries. The final affine selector-label clarification was a later visible-text repair; it changed no native procedure or counted bound. Its final script/figure identities are checked again in the archive replay.

The assembled archive was then extracted to a different directory and replayed from that relocated root. `verification-relocated.json` records PASS from 22:44:56 to 22:45:21 UTC. All 377 entries in that package's SHA256 manifest matched, all 198 original frozen paths remained unchanged, and every native checker returned zero. This replay verified the final affine selector wording and current script/PNG/SVG/font identities, together with the final B3 construction and its preserved 26/26 mean failure. A separate identity check verified all 17 entries of the affine author's final manifest. The final bundle adds these verification records and the updated report/work log; its executable code and native assets match the relocated, tested version. Assembly checks ZIP CRCs and every packaged file digest. These are reproducibility and identity results, with the empirical and general-coverage limits stated below.

Neither the replay nor the package hashes certify arbitrary proof prose, human perception, a reader's unobserved internal actions, a causal advantage of spatial arrangement, or general discovery coverage. Those boundaries are retained in the machine-readable result. Hashes preserve file identities; they do not authenticate an external chronology or enforce separation among AI roles.

| Obligation from request 02 | Result in this response |
|---|---|
| Start from the solved relative calculus and fair search | Prior results acknowledged and exact cited archive identity checked |
| Generate a graphical interpretation from native inputs without a supplied winning picture | Proved finite-question, product, residual and affine compilers; three original native constructions and later B4 |
| Preserve one native witness across readings | Proved row/tuple rules and observed retained B2 transition tuple |
| Distinguish information limits from search/procedure failure | Exact order control, attained function-envelope limits, missing-source alternatives and separately recorded failed reading budget |
| Finish a useful qualified figure when the old target is impossible | Sharp Lipschitz-2 mean figure and still-valid cell estimates |
| Prospective independent handoffs | Documented AI role separation, later repairs and B4 preference-before-drawing; successful and failed traces retained; no human study |
| Price native, prepared and search alternatives under equal permissions | Native work and concrete prepared alternatives recorded; no new fair-search runtime benchmark or overall discovery-cost measurement |
| Supply a coverage argument from the independently stated native remit | Finite-interface relative theorem completed; **open** for an adequate route into the proved constructions across the broader remit, without demanding universal optimality |
| Handle unsettled mathematical interest without a graphical oracle | B4 supplies one native preference before drawing; **open** for general adequate elicitation or open inquiry |
| Establish human reading, learning or timing claims | **Not established:** no such empirical observations were collected |

## References and evidence provenance

- The attached `Q199-request-02.md` fixes the commission.
- The exact [completion criterion at commit 86a2d47](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/86a2d47/docs/research/completion.md) fixes the distinction between particular subject completion and general closure.
- The [prior evidence archive at commit 5d0d3e2](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5d0d3e2/docs/research/responses/pending/Q199-complete-evidence.zip) supplies the already-solved results. Its byte identity was checked as stated in §1.
- `coverage_audit.md` gives the independent mathematical audit and full qualifications of the finite-question theorem.
- `final-closure-audit.md`, `factorization_check.py`, and `factorization-results.json` give the additional product-factorization theorem, its executable checks and its exact limit.
- `final-program-closure-attempt.md`, `residual_program_check.py`, and `residual-program-final-results.json` give the native residual construction, complete logical costs, finite checks and register-memory counterexample.
- `final-native-program-attempt.md`, `affine-native-extraction.py`, `affine-native-extraction-results.json`, and `final-affine-review.md` give the fourth construction, its native closure/extraction proof, explicit scalar loops, fixed worksheet, costs and independent audit.
- `full-dispatch-audit.md` separates the typed B3 mean subroutine from complete mixed-session source and question-kind processing.
- `final-B3-complete-reader-attempt.md`, `final-b3-interface-provenance-addendum.md` and `final_b3_reader_investigation/` give the finished conditional 20/24 maximum branch, preserved 26/26 mean limit, exact restricted Kraft obstruction and corrected later-interface provenance.
- `final-criterion-review.md` distinguishes completed sufficient relative results from the broader native adequacy/interface-extraction obligation; it does not require universally optimal diagrams or classify every smaller budget.
- `method-v1.md`, `precommit-record.json`, and `root-work-log.md` document the frozen procedure, source briefs and assistance.
- `control.py` and `controls.json` give the exact finite controls and their scope.
- The brief, designer and recipient directories in the evidence bundle provide the native sources, drawings, complete code and prospective handoff records.
