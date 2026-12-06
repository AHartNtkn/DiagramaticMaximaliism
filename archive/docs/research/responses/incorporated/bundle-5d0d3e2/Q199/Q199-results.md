# Q199 — A constructive operational theory, its limits, and independent trials

## Result and status

**The unrestricted objective in Q199 is not established by this work.** The completed results are an exact theory for specified finite operational problems; a reduction of bounded designs on infinite native subjects to explicit native proof obligations; a working design procedure; an executable finite synthesizer; and independently selected, blinded software-agent trials with actual figures. These results do not establish affordable discovery of useful visual interpretations for arbitrary mathematics and human readers.

That distinction is substantive. The referenced project already reports complete searches within bounded design languages and explicitly identifies general discovery as unfinished. Replacing its vocabulary with “all diagrams” would not repair that gap. The theorem here instead states exactly what must be finite, what native facts must be established, which operations a reader has, and what exhaustive synthesis costs. The trials are allowed to reject the stronger claim. They are not counted as human observations.

All new mathematical claims below have proofs. `exact_design.py` checks the finite constructions and counterexamples using only Python's standard library. The accompanying trial bundle preserves native briefs, frozen instructions, figures, producers, failed proposals, independent questions, recipients' answers, and verification records. Nothing depends on an unperformed human experiment.

## 1. Specify the design problem before choosing marks

Write a brief as

\[
I=(S,W,A,Q,Y,G,M,R,B,\preceq).
\]

The entries mean the following.

| Entry | Meaning | How it is obtained |
|---|---|---|
| \(S\) | Original subject description, including the intended semantics | The supplied equations, specimen, models, rules, or mathematical text |
| \(W\) | Legal native situations, including histories when history matters | Interpret \(S\); prove any conversion to a finite table or another mathematical description |
| \(A\) | Available source inspections and interventions, their possible reports, timing, and costs | The available records, APIs, instruments, permitted calculations, or explicit mathematical access |
| \(Q\) | Permitted question and interaction histories | The stated use; otherwise native proposals plus a declared preference or unresolved alternatives |
| \(Y\) | Native answers, constructions, or witnesses | The output requested by the use, with exact identity and equality conventions |
| \(G\) | Acceptance relation for the **whole** native response history | Translate the native task literally, preserving “all,” “some,” “actual,” “possible,” and “exactly” |
| \(M\) | Display and implementation model | Available medium, resolution, actions, addresses, computational instructions, and their costs |
| \(R\) | Reader operations and prior knowledge | A stipulated formal reader, or independently collected observations supporting a restricted empirical model |
| \(B\) | Budgets for discovery, construction, storage, teaching, evidence retrieval, reading, and output | The independently fixed remit; do not choose these to make the algorithm succeed |
| \(\preceq\) | How feasible outcomes are compared | Stated priorities, workload, or an explicit decision to retain incomparable alternatives |

This is a specification of the obligations, not an assumption that they arrive already formalized. Translating a word problem into \(G\), discovering an invariant of \(S\), calibrating \(R\), and obtaining a needed record are work. Record the person or program that performs it, its evidence, and its cost. An unsupported mathematical translation is a failure at this stage, even if every later program runs correctly.

For a fixed specimen, \(W\) may be a singleton. Questions can still arrive after the figure is made. A singleton does not make answering them computationally free. A specimen-specific answer table in a legend, executable reader, or convention is advice transmitted to the recipient; charge its construction, size, teaching, and retrieval.

If no purpose is supplied, the source determines possible consequences, not their human importance. A useful concrete clarification asks about native outcomes: “Must the same selected witness survive both operations?” or “Do you need one feasible selection or every cheapest selection?” It does not ask the user to identify the winning geometry. When priorities remain unresolved, give exact capabilities and costs of alternatives. Do not declare the whole subject complete.

## 2. What information has to survive?

### Proposition 1 — Common acceptable policies

Let \(e:W\to E\) describe all evidence available when a response policy is selected. Assume the realized evidence set is finite, as in the bounded interface below; for an arbitrary infinite evidence family, assume the corresponding choice principle. For each \(w\), let \(\mathcal A(w)\) be the set of complete response policies accepted by \(G\). Policies include correlations among successive answers and preserved selections.

There exists a selector \(g\) with

\[
g(e(w))\in\mathcal A(w)\quad\text{for every }w
\]

if and only if, for every realized evidence value \(z\),

\[
\bigcap_{w:e(w)=z}\mathcal A(w)\ne\varnothing.\tag{1}
\]

**Proof.** A successful \(g(z)\) belongs to every set in the intersection. Conversely, choose a member of each nonempty intersection. For explicit finite sets this is a finite algorithm. For infinite sets the existence statement alone does not give a computable choice. ∎

If questions have independent answer requirements, a policy is an answer vector and (1) can be checked separately for each coordinate. If outputs must describe the same witness, the coordinates are not independent. Use the joint acceptance relation.

For a single-valued task \(f\), (1) becomes

\[
e(w)=e(w')\Longrightarrow f(w)=f(w'),
\]

equivalently the existence of \(h\) with \(f=h\circ e\). This establishes information sufficiency only. It says nothing yet about calculating \(e\), teaching \(h\), or executing \(h\) on actual marks.

### A three-case counterexample to pairwise testing

Suppose the acceptable witnesses in three native cases are

\[
\{r,b\},\qquad\{b,g\},\qquad\{r,g\}.
\]

Each pair admits a common answer, but all three together do not. A mark identifying all three cases cannot support a certain witness. Pairwise collision tests would miss this failure.

There are three incomparable sufficient two-part partitions: combine the first two cases, combine the first and third, or combine the last two. None refines both of the others. Thus witness tasks need not have one coarsest sufficient quotient. Returning incomparable alternatives has an exact mathematical reason here.

### A joint-use counterexample

In one native case acceptable response pairs are \(\{(0,0),(1,1)\}\); in another they are \(\{(0,1),(1,0)\}\). Either individual coordinate can be answered without distinguishing the cases. No single pair works for both. Two independently justified views do not establish a jointly justified selection.

### Proposition 2 — Exact static information requirement

Assume the figure is prepared before the question, no subsequent native access is allowed, and the decoder is fixed. Count all state-dependent legends and instructions as transmitted data. Let \(\chi_G\in\mathbb N\cup\{\infty\}\) be the least finite number of parts in a partition of \(W\) such that each part has a nonempty intersection in (1), taking infinity when no finite partition works.

Ignoring computation and reader restrictions, the minimum finite number of distinguishable display states is exactly \(\chi_G\). For finite \(\chi_G\), at least \(\lceil\log_2\chi_G\rceil\) bits must be transmitted; for infinite \(\chi_G\), no finite message alphabet suffices.

**Proof.** Preimages of display states form a permissible partition by Proposition 1. Conversely assign one display symbol to each permissible part and decode it to a common policy. ∎

The converse may require a large decoder. It is an information theorem, not a claim that an arbitrary symbol is a useful visual explanation. Interactive retrieval can evade a static storage bound by obtaining a question-dependent answer later; that retrieval must be charged.

## 3. How to obtain missing evidence before choosing a diagram

For finite deterministic, nondestructive source access with a finite inspection alphabet, let \(C\subseteq W\) be the situations compatible with reports already obtained. An inspection \(a\) gives a partition \(C_{a,r}\) by its possible reports \(r\). For unit-cost inspections, define

\[
V(C)=\begin{cases}
0,&\bigcap_{w\in C}\mathcal A(w)\ne\varnothing,\\
1+\min_a\max_{r:C_{a,r}\ne\varnothing}V(C_{a,r}),&\text{otherwise},
\end{cases}\tag{2}
\]

discarding inspections that do not reduce uncertainty, and taking the value to be infinity when no finite successful tree exists. Equivalently use backward induction with a fixed remaining horizon. Replace 1 by the inspection's specified positive cost for weighted access.

**Proposition 3.** Equation (2) gives the least worst-case inspection cost over every deterministic adaptive strategy in this access model.

**Proof.** Without an inspection, Proposition 1 is necessary and sufficient. Otherwise a successful strategy has a first inspection and a successful continuation for each possible report. This gives the lower bound. Attaching optimal continuations to a minimizing inspection realizes the bound. Induction on the remaining horizon completes the proof. ∎

This is a constructive answer to “What evidence should I seek?” It refers to native cases and acceptable answers, before choosing spatial marks. For destructive access, update both the native state and retained records after each action. For multiple roles, preserve each role's separate information. The recipient cannot use a source inspection known only to the constructor. A centralized belief calculation is not a substitute for these restrictions.

## 4. A coverage theorem that does not select a visual grammar

### Theorem 4 — Exact synthesis in a finite operational remit

Separate \(B\) into implementation budgets \(B_{\rm impl}\) and a discovery budget \(D\). For **every** starting description \(S\), access model \(A\), purpose relation \(G\), formal reader \(R\), implementation model \(M\), resource vector \(B_{\rm impl}\), and decidable comparison preorder \(\preceq\) satisfying all the following premises, there is a terminating synthesis algorithm. Its termination is not a promise to finish within \(D\):

1. The legal native scenarios and question histories have an effective finite enumeration, or a proved exact finite abstraction for the relevant behavior.
2. Device states, input and output alphabets, instruction set, address ranges, and interaction horizons are finite and independently specified.
3. Program lengths, executable steps, reader memory, convention length, and all counted native accesses have finite bounds. Correctness and run costs are decidable on the enumerated scenarios.
4. The finite operational model is the remit being claimed. Any assertion that it faithfully describes an actual reader or physical instrument has separate evidence. The comparison preorder is invariant under the stated equivalence of behavior and costs; strict dominance means one-way comparison without the reverse comparison.

The core theorem uses deterministic programs and correctness on every lawful run. Lawful source nondeterminism is checked universally. If a finite random-source model and exact probability thresholds are supplied, the same finite program enumeration can instead evaluate the finite execution distributions and their declared acceptance/cost predicates; no unmodelled randomness or human error rate is inferred. The executable example below uses deterministic exact inspections.

The algorithm returns either:

- every nondominated correct implementation, modulo equality of its permitted behavior and counted costs; or
- a finite certificate that every implementation within those bounds fails.

It jointly ranges over source inspections, what marks are made, instructions taught, interactions, and ways of reading native answers. The decoder need not be known first. No preferred graph, region, coordinate, or chart grammar is required.

**Construction.** Enumerate every program over the stipulated finite instruction alphabet up to the program-length bounds. Enumerate permitted initial settings, teaching strings, and persistent memory states. Execute each program for at most its step bounds on every legal native scenario and question history. Enforce each role's observation restrictions. Reject any incorrect response, unsupported physical action, or budget overrun. Compute the nondominated set using \(\preceq\).

**Coverage proof.** Any admissible implementation has one of the enumerated finite program strings, initial settings, and instruction strings. Every permitted execution is among the checked finite runs. Therefore every admissible correct implementation survives, and every surviving implementation is correct under the operational specification. Pareto filtering removes exactly dominated survivors. ∎

Enumerating extensional decision tables is an alternative only if their implementation costs are the declared costs. A short program can implement a much larger table. Replacing it by an explicitly stored table and charging constant-time lookup would change the remit.

This theorem is stronger than a catalogue in a designer-supplied geometry because it does not exclude a mechanism merely for using an unanticipated spatial relation. It is weaker than a practical universal invention theorem because the interface and its truth predicates must be justified and synthesis may be prohibitively expensive. “All physical diagrams” is not a justified paraphrase of “all implementations in \(M\).”

### Charge the search, not only its output

For a simple static model, suppose there are \(e\) producer-evidence values, \(d\) distinguishable patterns, \(q\) questions, at most \(a\) inspections, \(y\) native output symbols, \(r\) possible inspection replies, and reading horizon \(h\). There are \(d^e\) encoders. A deliberately loose bound on reader-tree descriptions is

\[
(a+y)^{q(1+r+\cdots+r^h)}.
\]

Verification additionally traverses the native cases and branches. This bounds a particular exact search; it is not a lower bound on all designers. If its work exceeds the discovery budget, report that fact. Do not infer that no affordable design exists.

The total comparison is

\[
C_{\rm total}=C_{\rm translate}+C_{\rm discover}+C_{\rm prove}
+C_{\rm construct}+C_{\rm teach}
+\sum_{i=1}^{n}(C_{\rm retrieve,i}+C_{\rm read,i}+C_{\rm output,i}).\tag{3}
\]

State whether a native fact is retrieved once, retained between questions, or recomputed. The same source access and retention policy must be offered to the native and prepared-diagram baselines. Without a supplied workload \(n\), compare cost functions or retain alternatives.

### What the executable synthesizer establishes

`exact_design.py` implements the static part: every evidence-respecting encoder into an explicit finite device is examined; minimum worst-case reader trees are derived by (2); and every returned reader is replayed against the native answer relation. It optimizes inspection cost, not total human or designer cost.

With four native cases \((a,b)\in\{0,1\}^2\), the questions are \(a\) and \(a\mathbin\oplus b\). The independent device consists of two binary-height marks, each individually inspectable. Exhaustion of all \(4^4=256\) encoders discovers, among eight equal optima, the encoding

\[
(a,b)\longmapsto(a,a\mathbin\oplus b).
\]

Each question then needs one inspection; displaying \((a,b)\) requires two inspections for parity. Change the native requested quantity to \(a\land b\). The old encoding requires two inspections for that quantity; a newly synthesized encoding needs one. If the constructor receives only \(a\), parity is impossible for every encoding and decoder because the two values of \(b\) remain indistinguishable.

This is a complete synthesis result for that device. The improvement is paid preprocessing and a changed convention. A prepared symbolic two-field record achieves the same inspection counts, so it supplies no evidence of a uniquely geometric or human advantage.

## 5. Infinite native subjects: finite explicit obligations

Finite display precision does not make an infinite mathematical task decidable. Nevertheless a finite-budget implementation has finitely many possible local histories when its access addresses and reports are finite.

For a candidate implementation \(P\) and each terminal history \(t\), derive an **exact** native formula \(\operatorname{Consistent}_P(w,q,t)\) from the source and access semantics. Here \(w\) includes a complete lawful hidden trajectory and every permitted nondeterministic choice. Let \(\alpha_t\) be the finite emitted token sequence and \(\delta(w,q,\alpha_t)\) its native denotation. References to an input entity can make that denotation depend on \(w,q\). Its correctness obligation is

\[
\forall w\,\forall q\;
\bigl(\operatorname{Consistent}_P(w,q,t)
\Longrightarrow G(w,q,\delta(w,q,\alpha_t))\bigr).\tag{4}
\]

For sequential uses, \(t\) and \(\alpha_t\) record the full response history and \(G\) checks the required common witness. Timeouts, deadlocks, illegal actions, and absent required outputs are terminal failures, rather than omitted runs. Role-information restrictions are finite implementation checks. Costs determined by the finite machine are finite checks too. A native access cost depending on an unbounded \(w\) instead appears as a further native predicate in (4); it is not automatically decidable. An overapproximation to \(\operatorname{Consistent}\) can establish soundness, but not the converse in the next theorem.

### Theorem 5 — Finite native-obligation compilation

Every bounded implementation in the stipulated finite operational model is correct exactly when its finite collection of obligations (4) and its finite operational checks hold. Enumerating all bounded implementations therefore reduces discovery within that remit to finitely many explicit native sentences.

**Proof.** Each legal run ends at one enumerated terminal history. If (4) holds there, the response is accepted. Conversely, if an obligation fails, a native situation and query realizing its antecedent supply a failed run. The operational checks separately exclude forbidden costs and information use. ∎

This avoids an expert asked to recognize a winning drawing. The unresolved questions are native propositions with explicit quantifiers. But deriving their truth can require substantial mathematics. The reduction has not discharged them.

There are four legitimate ways to finish those obligations:

1. Evaluate the exact finite native data.
2. Prove an exact finite abstraction preserving the admitted observations, actions, acceptance relation, and relevant costs.
3. Supply native proofs or counterexamples for the generated obligations.
4. Use a declared sound proof system and search for certificates, with completeness restricted to designs whose obligations have proofs in that system.

In the fourth case, dovetailing programs and finite proofs is a positive semidecision procedure. It need not terminate when no certificate exists. A finite abstraction that only simulates native behavior can prove a design sound; completeness or optimality needs a converse preservation argument. Cost-preserving abstraction additionally needs bounded translations of native and abstract operations.

An extra premise such as “the parameter is separated from zero by a known rational gap,” “these are all the legal finite states,” or “this finite quotient preserves every permitted continuation” is independently mathematical. “There exists a useful visual interpretation that the expert will identify” is not a discharged premise.

## 6. A designer's working procedure

The procedure below uses the preceding proofs without pretending that its heuristic order exhausts inventive insight. The exhaustive control is Theorem 4; the affordable proposal sequence remains a practical method whose success must be tested.

### Two exact mechanisms for revision and clarification

**Counterexample-guided completion.** Let \(\mathcal P\) be the finite set of implementations admitted by Theorem 4, and suppose the native verifier either certifies a candidate or returns a native failed case. Propose any surviving implementation. On failure, discard every implementation failing that same case. At least the proposed implementation is removed, so after at most \(|\mathcal P|\) rejected proposals the process either succeeds or exhausts \(\mathcal P\). In the latter case the retained native cases collectively refute every implementation. This is a finite cover certificate, not an inference from a timeout. With infinite native \(W\), the result is conditional on an exact verifier; inability to find a proof is not a counterexample. This establishes completeness of the revision loop, not the affordability of candidate selection or verification.

**Why some failures force a different proposal.** If an intermediate native observation \(e\) merges a set of cases whose common accepted-policy intersection is empty, every encoding and reader that depend only on \(e\) fail by Proposition 1. A layout change preserving that information cannot repair the proposal. The designer must change the retained information, acquire evidence, change the use or success criterion with authorization, or return a qualified alternative. This is a necessary repair condition, not a list of fashionable diagram types.

For an independently specified finite family \(\Theta\) of still-possible uses, compute the feasible implementation sets \(\mathcal D_\theta\). One design can safely finish before the use is clarified exactly when \(\bigcap_{\theta\in\Theta}\mathcal D_\theta\) is nonempty. Otherwise native questions about the intended use split \(\Theta\); the same decision-tree recurrence as (2) minimizes clarification cost when replies and costs are explicitly given. The proof is again the common-choice argument. This requires the family \(\Theta\) to account for the actual unresolved interests. An arbitrary designer-selected menu cannot justify a claim about all interests.

As an exhaustive finite control, if both native cases \(W\) and meaningful native outputs \(Y\) are finite, every nonempty acceptable-answer assignment is one of \((2^{|Y|}-1)^{|W|}\) relations. One can enumerate their attainable capabilities without selecting geometry first. The meaning of \(Y\), admissible interaction histories, and any ranking still come from the native brief and preferences. This control shows what has been excluded; it does not establish that listing those relations is a useful way to discover human interests.

### Step 1: preserve the native force of the brief

Identify what varies and what is fixed, when a query arrives, what the constructor and recipient can inspect, and what counts as a complete native answer. Separate a trace from its endpoint, one witness from all witnesses, and existence from a selected realization. If the brief is incomplete, produce a small pair of native uses whose difference would affect a design choice, then obtain a choice or retain both.

### Step 2: generate candidate mathematics before choosing a visual reading

Compute or derive concrete candidates: answer profiles, legal continuations, inverse images of an available map, dependencies of a native proof, minimal enabling or obstructing sets, or correlated selections. These are candidate-generation operations, not a universal taxonomy. Record which one the designer actually proposes and the native calculation that motivates it.

This is where an auxiliary set, order, action, factorization, or invariant can first appear. The theory gives a test for it: does the required answer policy factor through the proposed information, with a realizable decoder and acceptable cost? It does not credit the auxiliary construction as free.

### Step 3: reject information loss using a native witness

Use (1), including higher-order incompatibility sets and the joint uses. On failure, retain the exact compatible native cases and the conflicting output requirement. Choose among obtaining new evidence, retaining a different native quantity, changing the requested guarantee, or keeping alternatives. Equation (2) selects further observations when the finite access model applies.

### Step 4: propose and warrant an operation on visible marks

Specify the physical action literally: compare two registered heights, follow an arrowhead to a labelled endpoint, test whether a dot is aligned with a requirement label, or combine two selected parity readings. Give the native interpretation and prove the relevant implication in both directions when exact recovery is promised. Charge reading the labels, retaining a predecessor, learning the convention, and returning the native witness.

For a finite exact interface, synthesize encoding and reader together. Otherwise construct a candidate and produce obligations (4). Accidental alignment, proximity, crossing, or area carries no licensed meaning merely because it is visible.

### Step 5: make a substantially different proposal when needed

A failure identifies what must change. If equal summaries hide different legal continuations, retain additional state or histories. If a witness does not follow from an existence summary, expose a witness relation and a selection rule. If an adequate quantity is expensive to inspect, change the physical operation or add a view. If two views choose incompatible witnesses, retain their native correspondence rather than displaying unrelated marginal answers.

Trying a different color scheme without changing the failed information or reading obligation does not answer the counterexample.

### Step 6: compare the whole task and freeze the proposal

Compare direct native reasoning and a strong prepared aid with identical access. Use (3). Remove the claimed geometry while retaining its labels and information; test what changes. Test an inference suggested by the layout but not warranted by the convention. Freeze the proposal before new questions are announced. The recipient must name the marks used and return a native answer; access to the producer's hidden calculation is not a reading of the figure.

### Step 7: stop for the promised uses in combination

A stopping certificate consists of the native scope, complete allowed question/intervention histories, exact joint acceptance relation, warranted mark operations, validated costs, and a coverage proof. An infinite family needs a native induction, exact abstraction, or another proof covering the entire family; successful samples do not suffice.

Stop a selected one-figure brief when that certificate is complete. Stop with a familiar figure or symbolic method when it satisfies the stated comparison. Return incomparable alternatives when no preference has been supplied. A newly requested consequence reopens the contract; it does not prove the previous scoped certificate false. A missing correctness or cost proof within the original contract remains an open obligation.

## 7. Limits with explicit competing cases

### 7.1 Source-access lower bounds cover every diagram

Let a native input be \(n\) unknown bits, with access to individual bits. Ask for their parity. Any deterministic adaptive strategy reading fewer than \(n\) bits leaves an unread index. Flipping that bit preserves the entire transcript and reverses the required answer. Thus every correct strategy needs \(n\) source inspections in the worst case, counting constructor and recipient together. The argument does not restrict layouts or drawing templates.

With all bits read, parity can be precomputed and displayed with a one-bit convention. With fewer observations, display the retained bits and the two possible parity values. A native equation fixing the remaining parity changes the conclusion without specifying a picture. `exact_design.py` confirms the exact decision-tree values for \(1\le n\le7\); the proof covers every \(n\).

For a static figure answering arbitrary future membership questions about \(S\subseteq\{1,\ldots,n\}\), no later source access, and a fixed decoder, all \(2^n\) subsets require different display messages. Therefore at least \(n\) bits are necessary. This bound includes arbitrary encodings and conventions with state-dependent data charged. It does not apply when an external source can be queried after the membership question arrives.

### 7.2 Exact zero cannot always be settled by finite approximations

Let \(x\ge0\) be accessed through nested rational intervals whose widths tend effectively to zero. The use requires deciding whether \(x=0\). Along an allowed zero transcript with finite reports \([0,2^{-j}]\), let \(N\) be the largest precision inspected. A sufficiently small positive \(x\) admits the same finite reports and requires the opposite answer. Hence no correct finite-observation strategy can always terminate, regardless of its display.

A known native promise \(x=0\) or \(x\ge\delta>0\), with rational \(\delta\), makes a report of width less than \(\delta\) sufficient to distinguish the cases. Another qualified figure displays a certified interval and marks the unresolved zero case. A symbolic proof of equality is different source evidence. This is a limitation of the access, not a limitation of one coordinate chart.

### 7.3 Symmetry can forbid a distinguished selection

Take an unlabeled two-element set and require a unique selected element preserved by every automorphism. Its transposition fixes neither element, so such a selection is impossible. Two displayed alternatives are attainable. Adding a native order, a selected input, or a declared orientation can select one. Arbitrary layout placement does not create a natural native distinction.

### 7.4 Preferences are not consequences of mathematical semantics

Suppose two sound aids have costs \(c_1(n)=n\) and \(c_2(n)=10+n/10\) under an agreed workload model. The first is preferred for one query; the second for sufficiently many. Both workloads are compatible with the same subject and access. The subject alone cannot select between them. Asking for a usage horizon or returning both cost functions resolves the missing preference without asking for a visual idea.

### 7.5 Finite reader trials do not establish universal human behavior

For any finite observed trial set and an untested interaction, two reader response functions can agree on all observed trials and disagree on the untested interaction. Therefore the trials alone imply no universal reader guarantee. An independently restricted reader model, exhaustive testing of a finite response domain, or explicit statistical assumptions can justify a narrower claim. The software-agent observations below cannot be relabelled as human perception or learning results.

### 7.6 The role of undecidability

Given a program \(P\), consider the one-query brief “Does \(P\) halt?” One of the two constant one-bit displays is correct. A total effective designer always selecting the correct bit would decide halting: running the designer and reading the bit would be a decision procedure. This rules out that automatic guarantee even though correct tiny displays exist individually.

It does **not** refute Q199 as written. Q199 allows mathematical contribution, conditional conclusions, and qualified alternatives. The finite-obligation theorem describes what such contribution must prove; it does not make all true native obligations decidable. Undecidability must not be used to excuse an unrelated unattempted visual construction.

## 8. Redescription, changed law, and changed use

Suppose bijections on native situations, query histories, and answers transport \(G\) exactly. Conjugating the encoder and native decoder by those maps preserves correctness: corresponding runs return corresponding accepted answers. If access operations, reader actions, and costs also correspond step for step, the feasible cost sets correspond too. This proves semantic invariance and, under the stronger premise, resource invariance.

A compact formula and an explicit table can denote the same finite relation while having different loading costs. Equal denotation alone does not justify equal effort. Likewise an added law can merge or split acceptable-policy intersections; removing access can merge evidence classes; a stronger use can require preserving a previously irrelevant identity. Each change has a precise place in (1)–(4) and can reopen a stopping certificate.

## 9. Frozen trials and actual native recovery

### Trial design and its limitations

A fresh-context selector chose the mathematical sources, native uses, budgets, held-out questions, changed laws, and name bijections without seeing a visual method. It was prohibited from proposing a diagram. The method in `q199_trials/method_v1.md` was frozen before the administrator read the public sources. One fresh-context designer received A and B; another received C. Neither received the question bank or an intended visual interpretation. Their source access, manual choices, failed proposals, code, figures, and hashes are retained. Two different fresh-context recipients subsequently used the committed PNG figures and conventions.

These are software-agent handoffs. The agents used the same model family and a common filesystem; access masking was by instruction, not operating-system isolation. They are not human observations or independent population samples. The selector intentionally chose tractable finite examples. Every trial had a specified native use; discovery of the use itself was not experimentally tested.

| Brief | Native specification and promised outputs | Frozen aid | Exhaustive original-family verification |
|---|---|---|---:|
| A: fixed procurement instance | Six requirements, eight priced packages; arbitrary nonempty target and up to three unavailable packages; minimum cost and every optimizing selection | 71 irredundant selections, ordered by price, with package labels and requirement dots | 5,859 joint questions |
| B: conversion laws | Integer states \(x,y\ge0\), \(x+2y\le8\); legal operations; exact lengths 1–6; all endpoints and one target witness or NONE | 25 labelled states and 44 directed, letter-labelled arrows | 3,750 joint questions |
| C: linear measurement laws | Five setting bits, six measurements; all realizations, all universally valid parity readouts, both value sets and their equality | A five-vertex path and a measurement/cut incidence grid | 2,048 joint questions |

The complete public data and independent native verification programs are in the trial bundle. Counts are finite exhaustions of the specified families, not sample-based estimates.

### A — A fixed-instance opportunity, with two rejected constructions

The eight package records are

| Package | Requirements | Price |
|---|---|---:|
| a | u, v | 4 |
| b | v, w, x | 5 |
| c | u, w, y | 6 |
| d | x, z | 3 |
| e | y, z | 4 |
| f | v, y | 3 |
| g | u, x, z | 6 |
| h | w, z | 4 |

The first proposal ranked newly covered requirements per unit price. For target \(\{u,x,z\}\), it chooses \(d\) then \(a\), costing 7, whereas \(g\) costs 6. The next proposal kept only cheapest selections for each complete coverage. That loses answers when a package is unavailable: for the full target, forbidding \(c\) makes \(\{a,b,e\}\) and \(\{f,g,h\}\) optimal at 13, even though the unrestricted optimum is \(\{c,d,f\}\) at 12.

The accepted construction removes a selection only if deleting one selected package preserves its entire coverage. Positive prices prove that such a selection cannot optimize any permitted target/unavailability question: the deletion remains available, preserves every requested requirement, and lowers price. The remaining 71 records therefore suffice for every promised query. The reader rejects unavailable selections and missing target dots, then returns every acceptable record in the first acceptable price tier.

This is a warranted familiar table. Preparation performed 255 coverage unions, 255 price additions, 481 redundancy comparisons, and 909 insertion-sort comparisons in the declared implementation. Querying examines at most 71 records, with symbol and membership retrieval charged separately. A prepared symbolic table with explicit coverage letters has identical answers and record counts. No geometric advantage was established.

### B — Legal intermediate states cannot be replaced by endpoint arithmetic

The three native laws are

\[
a:(x,y)\mapsto(x-2,y+1)\quad(x\ge2),
\]
\[
b:(x,y)\mapsto(x+1,y-1)\quad(y\ge1),
\]
\[
c:(x,y)\mapsto(x-1,y-1)\quad(x,y\ge1).
\]

The first proposal used counts of letters and their net displacement. From \((1,0)\), one \(a\) and one \(b\) have net endpoint \((0,0)\), but neither can be the first operation. An endpoint satisfying the arithmetic is not a legal construction witness.

The accepted figure draws exactly the enabled transitions. A recipient repeatedly follows all outgoing arrows, deduplicates destinations within each stage, and retains one predecessor per \((\text{stage},\text{state})\). Induction on the stage proves exact-length reachability and legal witness recovery together. The exhaustive checks reached a maximum of 42 arrow traversals per query under that frontier algorithm. A fully prepared transition table supports the same native algorithm. The drawing does not establish a lower operation count against that baseline.

The sequential supplemental recipient recovered

\[
R_5((6,1))=\{(2,2),(0,2),(5,0),(3,0),(1,0)\}
\]

and the actual five-arrow witness

\[
(6,1)\xrightarrow a(4,2)\xrightarrow a(2,3)
\xrightarrow b(3,2)\xrightarrow b(4,1)\xrightarrow b(5,0).
\]

The question was not given to the designer before freezing the figure.

### C — Two mathematically different readings and their relationship

The original measurement map over \(\mathbb F_2\) is

\[
m(x)=(x_1+x_2,\ x_2+x_3,\ x_3+x_4,\ x_1+x_4,
\ x_4+x_5,\ x_1+x_3+x_4+x_5).
\]

For a supplied report \(b\) and requested coefficient vector \(p\), the native obligations are

\[
X(b)=\{x:m(x)=b\},\qquad
Q(p)=\{q:\forall x,\ q\cdot m(x)=p\cdot x\},
\]

\[
V(b,p)=\{p\cdot x:x\in X(b)\},\qquad
W(b,p)=\{q\cdot b:q\in Q(p)\},
\]

including whether \(V=W\). A valid readout formula and a realizing setting are different native witnesses.

Before choosing the accepted drawing, the designer solved for settings from \(m_1,m_2,m_3,m_5\) and derived the report constraints. A proposed single-edge reading of \(m_6\) as \(x_1+x_5\) failed on \(x=00100\). The replacement makes \(m_6\) select separated path cuts. Its visible square incidences justify

\[
m_4=m_1+m_2+m_3,\qquad m_6=m_1+m_2+m_5.
\]

Every lawful report has two complementary settings. Universal readouts exist exactly when \(p\) has even total parity; then there are four. These statements and all joint empty-set cases were proved analytically and subsequently checked over every one of the 2,048 input pairs.

One unannounced question was \(b=100000,p=11000\). The recipient read the three squares in row \(m_4\), obtaining the impossible equality \(0=1+0+0\), so \(X=V=\varnothing\). It separately read the column equations and returned

\[
Q=\{100000,010011,011100,101111\},\qquad W=\{0,1\}.
\]

Thus the two value sets differ. Another question had both \(X\) and \(Q\) empty; the recipient correctly returned equality of the two empty value sets. This tests the relationship between readings, not merely the separate calculations.

The path/grid and a prepared native coefficient matrix admit the same scalar decoder. Replacing the geometric incidences by named support sets leaves its arithmetic count unchanged. The original formal maximum is 21 XORs and four ANDs under the stated retained-coefficient model, plus tests, retrieval, and output. No human speed or learning improvement follows.

### Recipient results and honest budget accounting

All **20** submitted native answers were correct: six original A, six original B, six C, and one new supplemental question each for A and B. Every required optimum set, endpoint set, submitted witness, readout set, value set, and equality judgment was checked. The grading code also checks the reported B frontiers.

The initial A/B administration exposed all twelve questions at once, violating its one-at-a-time protocol. The complete response file appeared 160 seconds after the common reveal. No valid per-question timing pass is claimed. Two independently selected new questions were then administered sequentially. Their conservative completion upper bounds were 58 seconds for A and 38 seconds for B, within the respective 120- and 150-second limits.

C preparation took 20 seconds before recording notes. Its six questions were correctly revealed one at a time, with conservative completion bounds of 58, 36, 43, 39, 49, and 33 seconds, each below 180 seconds. These bounds include scheduling and administrative delay. Recipients retained previously learned conventions and earlier calculations. Exact answer-token counts were not measured, and no complete resource-budget pass is asserted from elapsed time alone.

Primary construction budgets also remain qualified. Shared setup and source-writing costs prevented an unqualified A/B budget pass. The C designer exhausted its two local program executions reading the method and source; code verification and administrative hashing were disclosed external assistance after freeze. All repairs below are separately charged. These qualifications are part of the findings, not discarded failed runs.

### A concrete readback defect, then a repair

The original executable A reader extracted rows in XML order, although the convention specified visible panel/row order. Reversing spatially disjoint row groups changes no visible mark but caused **5,667 wrong answers out of 5,859**. Removing unused class metadata made the A reader see no rows and the B reader see no states. The prepared-baseline parsers had the same metadata dependency.

The separate corrected readers derive A order from visible coordinates, coverage from dots aligned with printed headers, B transitions from labelled-circle/line incidences, and direction from supported triangular arrowheads. The baseline readers parse printed records. They ignore unused metadata. All frozen original files and failure cases remain available.

The corrected aid and baseline readers passed **80,622** comparisons across 17 harmless versions: four A aid, four A baseline, five B aid, and four B baseline. These reuse the same native questions and are not independent reader trials. B transition painting order was preserved because lines and white label backgrounds overlap; only proved harmless changes were called visually unchanged. The final complete audit execution took 1.681344 seconds, separately from manual correction work.

The extraction guarantee is for the files' stated SVG primitives and tested harmless changes. It is not an arbitrary raster-recognition theorem or a human perception model. The recipients used rendered images, while the exhaustive formal readers use explicit vector geometry and printed text.

## 10. Changed laws and meaning-preserving redescriptions

The selector committed these changes before seeing any proposed aid. They were disclosed to the designers only after the original artifacts froze. The repair work and rendering failures are logged separately.

**A: forbid buying \(d\) and \(f\) together.** The original deletion proof survives because the new admissibility condition is preserved by taking subsets. Remove the seven affected rows, leaving 64. Every one of the 5,859 native questions was rechecked; 567 complete answers change. For the full target with nothing unavailable, the former optimum \(\{c,d,f\}\) at 12 is forbidden. The revised answer is cost 13 with all three optima \(\{a,b,e\},\{a,c,d\},\{f,g,h\}\).

**B: replace \(b\) by \((x,y)\mapsto(x+2,y-1)\).** This reverses \(a\) on its legal edges and introduces cycles. The previous acyclicity argument no longer applies. Exact-stage predecessor records remain valid; a global visited-state rule would lose later revisits. The revised graph still has 25 states and 44 labelled arrows. All 3,750 joint questions were rechecked, and 131 of the 150 start/length endpoint sets change.

**C: replace only \(m_6\) by total setting parity.** The old four path readings identify \(00000\) and \(11111\); the new sixth measurement distinguishes them. Proposition 1 proves that changing only the selected cuts cannot work. The repaired figure adds \(\tau=x_1\) and uses

\[
m_6=\tau+m_2+m_5,\qquad \tau=b_6+b_2+b_5.
\]

The only report constraint is now \(b_1+b_2+b_3+b_4=0\). Each lawful report has one setting, and every target vector has two universal readouts. In particular, \(m_2+m_5+m_6\) now reads \(x_1\), a reading impossible under the original laws.

Merely adding the anchor while keeping the original left-prefix target rule also fails: for \(p=10000\), that expression yields \(x_5\). The accepted repair uses total parity at the anchor and coefficient sums to the right of each path cut. Both failed proposals are recorded with exact native counterexamples. All 2,048 repaired joint cases were verified. Its declared optimized maximum is 22 XORs and five ANDs, plus tests, retrieval, and output; equally prepared symbolic reasoning matches it.

**Renaming changes no laws.** Separate figures rename the original A packages/requirements, B coordinates/operation letters, and C coordinates/measurements by explicit bijections. Forward and inverse answer translations preserve every original question's native answer. All original-family cases were checked. The C figure performs 19 visible label substitutions and teaches 11 name bindings; named input/output adaptation has separately counted lookup costs. No claim of cost-free unfamiliar naming is made. These figures are not the revised-law figures.

## 11. What is closed, and what remains open

| Obligation in Q199 | Established here | Remaining limitation |
|---|---|---|
| Explicit quantifiers and distinguishable outcomes | Theorems 1–5, exact budgets and comparison assumptions, constructions/alternatives/conditions/limits kept distinct | No blanket outcome guarantee within an arbitrary discovery budget |
| Coverage beyond successful examples | All bounded implementations in the specified finite machine; finite native-obligation compilation for broader sources; complete finite counterexample elimination | Reader/model acquisition and native proof costs are not discharged by that enumeration |
| Independent material and designers before revealing the visual idea | Three independently selected sources, two designers, two recipients, frozen artifacts, failed proposals, 20 correct native responses | Software agents only; stated-use cases only; construction and initial timing qualifications retained |
| Direct/native and strong prepared comparisons | Complete same-access baselines and geometry ablations; preparation, teaching, retrieval and output distinguished | No measured human benefit or verified exclusive geometric advantage; some costs remain unmeasured |
| Limits with substantive reasons and attainable alternatives | Common-policy obstructions, exact access and storage lower bounds, zero-testing limit, symmetry and preference obstructions | These do not prove all remaining general discovery questions impossible |
| Correct response to law changes and pure redescription | Three native-law repairs and three separate original-law name transports, with exhaustive checks | Scope is the specified native families and reader operations |

The **mathematical finite synthesis problem** is completely characterized under the stated operational premises. The **original unrestricted research objective** is not closed. In particular, no proof here turns an arbitrary compact subject and initially unsettled human interests into affordable, warranted visual interpretations while accounting for every consequential residual. The working proposal steps can make and test inventions, but their affordable reach has not been proved exhaustive. The independent trials do not repair that missing theorem, and generic undecidability does not justify declaring it unattainable.

Accordingly, this deliverable is a proved conditional theory, executable constructions, tested handoffs, and repaired defects. It is not a claim that Q199's completion standard has been met, and it is not a roadmap presented in place of results.

## 12. Deliverables and reproducibility

`Q199-figures.html` embeds the actual original figures, prepared baselines, law repairs, and original-law relabelings. It needs no network access. `Q199-evidence.zip` preserves all sources generated for the trials, the original request, proofs, frozen method, question bank, failures, code, responses, corrected readers, cost records, and hash manifests. Downloaded project-reference pages are cited below rather than republished.

After extracting the archive, run:

```bash
python3 Q199/verify_all.py --out q199-replay.json
```

The replay requires only Python's standard library. It first checks frozen hashes, makes a temporary copy, and runs six verification groups: exact finite synthesis; corrected A/B aid and baseline extraction; original C joint cases; A/B repairs and relabelings; C repair and relabeling; and independent recipient grading. The final assembly replay passed all six groups and verified 36 unique frozen files in 3.263231 seconds. That is a replay measurement, not the cost of discovering, proving, constructing, teaching, or reading the designs. It does not modify the preserved evidence.

The original metadata-dependent parsers remain as historical evidence. Use `q199_output/visible_readback_audit.py` for corrected original A/B reading. The repair directories supply their complete revised producers and decoders. PNGs are already provided; optional rendering reproduction uses the separately recorded renderer and is not required for mathematical verification.

## References and relation to existing work

- [Project aim, fixed revision](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0816c2c/README.md).
- [Project coverage and declared gaps, fixed revision](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0816c2c/docs/research/coverage.md).
- [Project workflow for developing a subject, fixed revision](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0816c2c/docs/domain-problems/develop-a-subject.md).
- Tamara Munzner, [A Nested Model for Visualization Design and Validation](https://www.cs.ubc.ca/labs/imager/tr/2009/NestedModel/), 2009. It distinguishes domain characterization, abstraction, visual encoding/interaction, and algorithms, with different validation obligations. That separation is consistent with keeping the entries of \(I\) independently accountable; it is not a completeness theorem for invention.
- Matthew Brehmer and Tamara Munzner, [A Multi-Level Typology of Abstract Visualization Tasks](https://www.cs.ubc.ca/labs/imager/tr/2013/MultiLevelTaskTypology/), 2013. Its separation of why, how, inputs, and outputs supports task specification. It is not assumed to enumerate every possible native mathematical interest.
- Jill H. Larkin and Herbert A. Simon, [Why a Diagram is (Sometimes) Worth Ten Thousand Words](https://iiif.library.cmu.edu/file/Simon_box00068_fld05250_bdl0001_doc0001/Simon_box00068_fld05250_bdl0001_doc0001.pdf), 1987. Their comparison depends on the operations available on informationally equivalent forms. The formal operation counts here likewise do not by themselves establish human performance.
- Dominik Moritz et al., [Formalizing Visualization Design Knowledge as Constraints: Actionable and Extensible Models in Draco](https://idl.uw.edu/papers/draco), 2018 conference / 2019 journal. Draco uses a specified encoding language and constraint knowledge. Theorem 4 replaces a chosen visual grammar with a declared finite operational model, while retaining the need to justify that model and pay synthesis cost.
- Armando Solar-Lezama, [Program Synthesis by Sketching](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-176.html), 2008. Counterexample-guided synthesis gives a relevant search pattern; programmer insight and the specification remain substantive inputs. No claim of a new general synthesis algorithm is made here.
