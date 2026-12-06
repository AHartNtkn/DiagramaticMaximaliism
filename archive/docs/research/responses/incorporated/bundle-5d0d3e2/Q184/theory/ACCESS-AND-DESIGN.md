# Access, action, and a diagram before the question

## Status and scope

This note supplies a design rule and its mathematical boundary for Q184-request-05. It does not report a participant encounter. Its finite examples and infinite sequences are countermodels in proofs, not selected evaluation cases or scripted accounts of human discovery. Independent case selection, first-use records, graphical readback checks, and equal-information comparisons must be reported separately.

There are two different tasks.

1. **An investigator has not selected a question.** Supply justified ways to inspect and calculate with the native subject before that selection. A guarantee can concern which later questions the instrument can express and evaluate. It cannot concern which question the investigator ought to prefer without additional preferences.
2. **A user has an unstated criterion.** Determine which actions are warranted by accessible mathematical information and actual contact. A faithful native drawing can remain useful while the designer cannot yet choose the user's action. Contact can provide evidence about an existing criterion; it can also change that criterion. These must not be reported as the same event.

The recommended deliverable is a **native drawing with an explicit operation interface and an evidence ledger**. The native drawing identifies what its marks denote. The operation interface states which new expressions, comparisons, and source observations a reader can obtain. The ledger records what remains undecided and when a user or designer supplied a distinction. A single static picture is sufficient when it already supplies the required readback. A table or symbolic interface is sufficient under the same condition.

The mathematical claims below are proved here. The accompanying `verify_access_design.py` checks the finite countermodels and the finite optimal-policy construction on explicitly listed inputs. Those checks do not replace the proofs or establish a claim about human performance.

## 1. Specify the decision and the access separately

### 1.1 Native subject, purpose, and action

Let \(X\) be a precisely specified set of possible native states. A native state can be an element, a finite relational structure, a model of a theory, or an oracle supplied by a specified interface. This choice does not require that the designer knows every fact about a particular state. A mathematical specification and an accessible observation are different things.

Let \(\Theta\) be a set of possible user criteria, and let \(A\) be the set of possible terminal actions. A world is

\[
w=(x,\theta)\in W\subseteq X\times\Theta.
\]

An action is acceptable in world \(w\) precisely when it belongs to a specified nonempty set

\[
B(w)\subseteq A.
\]

Acceptance must be stated in terms of an externally checkable action, consequence, or independently supplied criterion. Defining \(B(w)\) to mean “whatever the proposed diagram makes the user do” provides no test of the design.

An action can include a procedure. If the objection concerns how a result was obtained, take \(A\) to be pairs \((a,\tau)\), where \(a\) is the terminal result and \(\tau\) is a finite sequence of named native operations. Distinct operation sequences must remain distinct even if their terminal results are mathematically equal.

For an investigator who has not selected a question, do **not** assert that some actual but concealed \(\theta\) already exists. Use a set of possible later questions to state the instrument's reach, and record the later selection as a new event. The hidden-criterion model applies only when evidence warrants stability of an existing criterion on the stated domain and time interval.

### 1.2 Who receives which evidence?

Evidence is relative to a specified decision maker. The designer, user, and combined designer–user process can have different access. A user may recognize the correct action without communicating the criterion. A drawing can let that user act correctly even though the designer cannot infer why.

Consequently, an impossibility for a recommendation made from the designer's evidence is not an impossibility for every useful drawing. When the user supplies private information during use, that information belongs to the evidence of the combined decision process.

Let \(h\) be a finite history of experiments and their replies. At history \(h\), the access contract permits experiments from a set \(E(h)\). In the deterministic model, world \(w\) determines a reply \(r_w(h,e)\) to each permitted experiment. The contract specifies replies and permissions for the entire protocol, not merely for experiments already tried. Permitted experiments can include:

- obtaining a native relation value or applying a native operation;
- asking the user for a free description;
- presenting a native case and observing an action;
- asking whether a specific proposed result or procedure is acceptable;
- obtaining a source proof or a new measurement unavailable in the current interface.

The access contract must state which of these are actually available. “The user would tell us” is not an observed contact event. An author-written reply establishes a conditional construction under that reply rule, not the recovery of an independently held purpose.

The residual set at history \(h\) is

\[
C_h=\{w\in W:\text{world }w\text{ agrees with every reply in }h\}.
\]

If \(W\) is a proposed hypothesis family rather than an independently warranted exhaustive family, every guarantee using \(C_h\) is conditional on \(w\in W\). An unexpected reply is a reason to reopen the family; it is not a reason to force that reply into an existing category.

### 1.3 All-access equivalence

Write \(w\equiv_E w'\) if every permitted finite adaptive protocol produces the same transcript in \(w\) and \(w'\). If the set of permitted next experiments can depend on the world, equality of observable permissions is required as well. Equivalence is therefore about **all accessible evidence**, including future permitted contact, not an exhaustive review of a finite list of earlier questions.

For stateless experiments \(e:W\to R_e\) with fixed availability, this reduces to

\[
w\equiv_E w'\quad\Longleftrightarrow\quad
\forall e\in E,\ e(w)=e(w').
\]

For noisy experiments the corresponding condition is equality of transcript distributions for every permitted protocol. The deterministic proofs below establish the main constructive result; equality of distributions gives the same impossibility for a guarantee of correctness with probability one when the required actions are disjoint.

## 2. Native readback and action adequacy are different assertions

A drawing \(D\) provides native readback for a declared query family \(Q_D\) when there is a specified reading procedure satisfying

\[
\operatorname{read}(D(x),q)=q(x)
\qquad(q\in Q_D).
\]

The reading procedure is part of the deliverable. A native identifier, a stored record identifier, an expression, and an equality class are different possible denotations for a mark. The legend must choose one. Two calculation records may evaluate to the same native element without being the same record. A quotient may identify two native elements without making them identical. An omitted relation tuple must not silently mean that the tuple is false if it has merely not been queried.

Native readback is not an action criterion. For example, take \(X=\{0,1\}^2\) and draw both bits exactly. At \(x=(0,1)\), the criterion “output the first bit” and the criterion “output the second bit” require different actions despite identical, complete native evidence. Conversely, a constant drawing suffices for the criterion “always output 0” while it cannot recover either input bit. These are mathematical counterexamples to either implication between unrestricted native faithfulness and task success.

Once a **particular** single-valued criterion \(c:X\to A\) is supplied, the exact requirement is simple.

### Proposition 1. Factorization criterion for a fixed use

For a native encoding \(d:X\to V\), a decoder \(g:d(X)\to A\) satisfying \(c=g\circ d\) exists if and only if

\[
d(x)=d(y)\ \Longrightarrow\ c(x)=c(y).
\]

**Proof.** If \(c=g\circ d\), equal values of \(d\) give equal values of \(c\). Conversely, for \(v\in d(X)\), define \(g(v)\) as \(c(x)\) for any \(x\) such that \(d(x)=v\). The stated implication makes this value independent of the choice of \(x\). Then \(g(d(x))=c(x)\). ∎

For multivalued acceptable actions, the corresponding condition is that every fiber \(d^{-1}(v)\) admit a common acceptable action. With finite \(A\), a fixed ordering of \(A\) constructs a decoder by choosing the first member of

\[
\bigcap_{x\in d^{-1}(v)}B(x).
\]

This proposition is a **test after a criterion has independent content**, not a method for inventing the criterion. One observed rejection need not establish the factorization on fresh inputs. A claimed general repair needs a mathematical proof on a stated input family, an independently supplied criterion, or a narrower claim limited to tested inputs.

These are set-theoretic existence statements. They do not establish that the decoder, its acceptable-action tests, or a selector from an infinite family is computable. For arbitrary action sets, a simultaneous selector requires a supplied selection rule or an appropriate choice principle. An executable action guarantee additionally requires an explicit decoder that terminates under the declared access, or effective finite tables from which one is constructed. The finite construction in Section 5 supplies such a decoder under its stronger assumptions. For example, an injective encoding of a program number loses no information, yet it does not make the program's halting behavior decidable.

## 3. What access can and cannot warrant

### Theorem 2. Access obstruction

Fix a deterministic adaptive procedure that must stop and issue one action using only the evidence permitted by the access contract. If it stops after history \(h\), that action is guaranteed acceptable precisely when it belongs to

\[
S(C_h)=\bigcap_{w\in C_h} B(w).
\]

In particular, if one all-access equivalence class \(C\) satisfies \(S(C)=\varnothing\), no such procedure can guarantee an acceptable action on every world in \(C\).

**Proof.** The action emitted at a leaf of the procedure is a function of the observed history. Every world in \(C_h\) yields that history, so the emitted action is acceptable for all those worlds exactly when it belongs to their intersection. If worlds are all-access equivalent, an induction on protocol length shows that the procedure asks the same next experiment and receives the same reply in each world. It therefore either fails to stop in all of them or stops with the same action. An empty intersection rules out the latter action being acceptable in all of them. ∎

The theorem concerns a forced action, not a forced picture. The same picture may expose several native readings and let a user select among them using information that the designer lacks. Such a design is useful without identifying the user's purpose. Its warranted claim is conditional: “if you require this result or procedure, these marks support this action.”

Pairwise disagreement is sufficient for the obstruction, but pairwise tests are not complete for multivalued actions. The three acceptable-action sets \(\{a,b\},\{b,c\},\{a,c\}\) have nonempty pairwise intersections and empty total intersection. A design policy must check the whole residual class, or a proved equivalent certificate.

### Corollary 2.1. Separate native and criterion deficits

If \((x,\theta_1)\) and \((x,\theta_2)\) require incompatible actions, no new calculation that is solely a function of \(x\) can distinguish them. A warranted choice needs criterion-dependent evidence, such as a reliable description, choice, contrast, or rejection from the user. If two worlds agree on every available contact reply but differ in a native fact needed for action, repeating those contacts cannot replace the missing native observation.

**Proof.** A function of the same \(x\) has the same value in both worlds. Replies assumed equal remain equal under adaptive composition, by the induction in Theorem 2. ∎

The categories are relative to access. A user who has seen the native fact may communicate it, so that contact becomes a native information channel. The labels “ask” and “calculate” do not determine informational power; their possible replies do.

### Proposition 3. All-access separation need not permit a finite decision

Let \(W=\{z\}\cup\{s_n:n\in\mathbb N\}\), where \(z\) is the all-zero binary sequence and \(s_n\) has a single 1 at coordinate \(n\). The only native experiments read one coordinate. Let \(B(z)=\{0\}\) and \(B(s_n)=\{1\}\). Every all-access equivalence class is a singleton, but no procedure using finitely many coordinate reads on every input can always return an acceptable action.

**Proof.** Any two distinct sequences differ at some coordinate, so their equivalence classes are singletons. Suppose a correct procedure stops on \(z\). It has then queried a finite set \(F\) of coordinates, all with reply 0. Choose \(n\notin F\). On \(s_n\), the procedure receives the same replies and therefore follows the same finite route and returns the same action. Correctness on \(z\) requires 0, while correctness on \(s_n\) requires 1, a contradiction. ∎

The best warranted drawing after finitely many zero replies shows those queried coordinates as zero and labels the remaining coordinates **unresolved**. A displayed 1 certifies action 1. No further finite selection of individual zero replies certifies action 0 in this family. To certify 0, the contract must supply a different kind of evidence: for example, a proved universal statement, or a finite domain bound followed by exhaustive reads. These are alternatives, not one uniquely least physical experiment.

Even full source readback does not imply a total algorithm for every later question. If a total algorithm \(H(p,x)\) decided whether program \(p\) halts on input \(x\), define a program \(D(n)\) that loops when \(H(n,n)=1\) and halts when \(H(n,n)=0\). Let \(d\) be its program number. Either value of \(H(d,d)\) contradicts the behavior of \(D(d)\). Thus an unrestricted promise to answer every question about native program text is impossible. A design must name its evaluable query class and distinguish an unresolved execution from a negative answer.

## 4. A genuinely least additional observation, when one exists

Experiments are compared here by information, not by visual appeal, cost, intrusiveness, or physical convenience. On a residual world set \(C\), say \(e\preceq f\) when there is a function \(k\) such that \(e=k\circ f\). Thus \(f\) supplies enough information to recover \(e\). Equivalently, every fiber of \(f\) is a subset of a fiber of \(e\).

### Proposition 4. Single-valued actions have a least abstract sufficient signal

For a fixed required action \(c:C\to A\), an experiment \(e\) permits a correct action decoder if and only if \(c\preceq e\). Therefore \(c\) itself is the least informative abstract sufficient signal.

**Proof.** A correct decoder is exactly a function \(k\) satisfying \(c=k\circ e\). The signal \(c\) is sufficient using the identity decoder, and the same equation proves it is below every sufficient \(e\). ∎

This identifies an information requirement. It does not make the experiment “tell me the correct action” available, derive an unstated \(c\), or choose a physical way to obtain it. If the access contract has no experiment supplying that signal, the theorem is an obstruction rather than a completed elicitation method.

The order here compares deterministic signals by set-theoretic recoverability. Its least signal need not be available or computable. Requiring computable recovery defines a different, explicitly effective comparison. Leastness is up to mutual recoverability of reply labels and concerns the action on the stated residual domain; it does not identify a person's whole criterion on future inputs.

For just two remaining worlds requiring disjoint actions, a binary observation distinguishing them is the smallest nonconstant abstract signal. A real request must additionally name a permitted experiment whose reply differs in those two worlds. A bit that separates two hypotheses need not resolve a larger residual family or support future inputs.

### Proposition 5. A least sufficient experiment need not exist

Let \(C=\{u,v,w\}\), with

\[
B(u)=\{a\},\qquad B(v)=\{a,b\},\qquad B(w)=\{b\}.
\]

The experiment with fibers \(\{u,v\},\{w\}\) is sufficient: choose \(a\) on its first reply and \(b\) on its second. The experiment with fibers \(\{u\},\{v,w\}\) is also sufficient. There is no least informative sufficient experiment.

**Proof.** A signal below the first experiment must assign the same value to \(u\) and \(v\). A signal below the second must assign the same value to \(v\) and \(w\). Hence a signal below both assigns the same value to all three worlds. But \(B(u)\cap B(v)\cap B(w)=\varnothing\), so that signal is insufficient by Theorem 2. A least sufficient experiment would have to be below both sufficient experiments, which is impossible. ∎

Accordingly, the warranted output can be several incomparable minimal contacts. To choose among them, use an explicit cost or burden constraint. There is no information theorem that supplies a universal ranking of such constraints.

A least signal is below every sufficient signal. A minimal signal has no strictly less informative sufficient signal. For an infinite permitted experiment family, neither existence nor effective enumeration of minimal experiments is assumed. A concrete sufficient discriminator and a proved lower bound remain useful when no minimum has been established.

For a possibly ambiguous reply, the correct robust condition is also explicit. Let \(R_e(w)\) be the set of replies that experiment \(e\) may return in world \(w\). One execution certainly distinguishes \(w\) and \(w'\) only if \(R_e(w)\cap R_e(w')=\varnothing\). If the intersection is nonempty, a reply in that intersection leaves both worlds possible. A prediction that two people might phrase their answers differently is therefore not a certainty of discrimination.

## 5. A conditionally optimal policy on the supported finite side

The preceding results are not a demand to remain permanently undecided. There is an exact constructive solution when the remaining possibilities and available contacts have a warranted finite description.

Assume:

- the residual world set \(C\), action set \(A\), and stateless experiment set \(E\) are finite;
- the acceptable-action sets \(B(w)\) and reply table \(e(w)\) are known for all listed worlds and experiments;
- all experiments remain permitted after every reply;
- each experiment has a specified positive cost \(\kappa(e)\);
- the actual world belongs to \(C\).

These assumptions are recognizable by inspecting the supplied table and its provenance. For human contact, the last assumption and the reply table require evidence or must remain explicit conditional assumptions. A designer-authored list of tasks is not evidence that its worlds exhaust a user's purposes.

For the executable version, world, action, experiment, and reply identifiers have finite exact encodings, all listed tables are supplied explicitly, and costs are positive rational numbers. The mathematical recurrence also makes sense with arbitrary positive real costs, without an automatic claim that their exact addition and comparison are executable. The tables' provenance, rather than their mere finiteness, must warrant their coverage of the intended decision.

For \(D\subseteq C\), define \(S(D)=\bigcap_{w\in D}B(w)\), and let

\[
\mathcal P_e(D)=\{D\cap e^{-1}(r):D\cap e^{-1}(r)\ne\varnothing\}.
\]

An experiment splits \(D\) when \(|\mathcal P_e(D)|\ge2\). Define a cost recursively on nonempty subsets of \(C\):

\[
V(D)=
\begin{cases}
0,&S(D)\ne\varnothing;\\[2mm]
\displaystyle\min_{e:\,|\mathcal P_e(D)|\ge2}
\left[\kappa(e)+\max_{D'\in\mathcal P_e(D)}V(D')\right],
&S(D)=\varnothing.
\end{cases}
\]

The minimum over no finite candidate is \(+\infty\). Each splitting child is a proper subset, so evaluation of the recurrence terminates. If \(V(D)=+\infty\), return an impossibility result for this finite contract and do not issue a guaranteed action. If \(V(D)=0\), choose a fixed member of \(S(D)\). Otherwise choose an experiment attaining the finite minimum and follow its reply branch. A fixed ordering resolves ties without claiming to rank mathematical interests.

### Theorem 6. Exact finite policy and its limit

If \(V(C)<+\infty\), the extracted deterministic policy has the least possible worst-case sum of experiment costs among guaranteed-correct deterministic policies using this contract. If \(V(C)=+\infty\), no such policy exists. Its cost is finite if and only if every equivalence class under the whole experiment set \(E\) admits a common acceptable action. The objective is worst-case realized total cost, not worst-world expected cost over randomized policies.

**Proof.** Induct on \(|D|\). If \(S(D)\ne\varnothing\), a zero-query correct action exists and no positive experiment cost improves on zero. Otherwise a correct policy cannot stop immediately. A non-splitting first experiment returns the same reply in every world of \(D\); because availability is fixed, deleting that experiment preserves the later policy and lowers its cost. Thus an optimal finite policy starts with a splitting experiment \(e\). On each reply class \(D'\), its continuation is a correct policy for a smaller set. The induction hypothesis bounds that continuation below by \(V(D')\), so its worst-case total cost is at least the corresponding term in the recurrence. Choosing a minimizing experiment and optimal child policies attains that term. If no finite term exists, no finite correct policy exists.

For the final assertion, a class with empty action intersection prevents every policy by Theorem 2. Conversely, ask every experiment in \(E\). The complete reply tuple identifies one whole-\(E\) equivalence class. A common acceptable action exists there by hypothesis, so this finite protocol is correct. The optimal policy therefore also has finite cost. ∎

This gives a reviewable design before further contact: an explicit decision tree, the exact contact requested at each branch, the unresolved alternatives, and the native readback needed at each terminal action. It is optimal only for the declared experiment set, response assumptions, acceptable actions, and cost. It does not rank interests or establish that a particular person obeys the assumed table.

The policy should preserve the complete native reply and offer an **unmodelled reply** branch. That branch records the response, stops claiming the finite guarantee, and enlarges or revises the hypothesis family. It must not silently translate free input into a predetermined task menu.

There is also an exact information limit. For finite stateless \(E\), let

\[
J_E(w)=(e(w))_{e\in E}.
\]

Every deterministic artifact computable solely from these experiments is constant on fibers of \(J_E\), so it factors through \(J_E\). Conversely, a display that makes every coordinate of \(J_E\) exactly recoverable discards none of this evidence. This is an information-maximal supported design, not a claim that its layout minimizes human effort. A complete labelled table with the same recovery property has the same informational status.

## 6. What finite menus, tables, and preset comparisons cannot guarantee

The limitation is a lost distinction, not the rectangular format of a table.

### Proposition 7. No postprocessing restores a collapsed distinction

Let \(s:W\to V\) be the complete evidence made available by a view or a fixed observation menu. Every result formed by any deterministic finite composition of functions of \(s(w)\) takes the same value in worlds \(w,w'\) whenever \(s(w)=s(w')\).

**Proof.** Every primitive output agrees in the two worlds. Applying a function to equal argument tuples gives equal outputs. Induction over the calculation expression proves the claim. Adaptive calculations also agree: equal current outputs cause the same next choice, and induction applies to the next output. ∎

Consequently, reordering rows, changing colors, aligning sketches, or adding comparisons computed solely from the same summary cannot repair an action distinction erased by that summary. A new native observation, a new contact reply, or access to an already available but previously omitted fact is required.

### Proposition 8. A finite-support menu cannot cover an open coordinate family

Let \(X=\{0,1\}^{\mathbb N}\). Suppose a fixed finite menu \(q_1,\ldots,q_m\) has finite coordinate support: for each \(i\), there is a finite \(F_i\) such that \(q_i(x)\) is determined by \((x_n)_{n\in F_i}\). Then there is a coordinate question \(c_j(x)=x_j\) that neither exhaustive use of the menu nor any comparison calculated from its replies can answer on every input.

**Proof.** The union \(F=\bigcup_iF_i\) is finite. Choose \(j\notin F\). Let \(x\) and \(y\) agree on every coordinate except \(j\), with \(x_j=0\) and \(y_j=1\). Every menu reply agrees by the support assumption. Every further calculation from those replies agrees by Proposition 7. Yet \(c_j(x)\ne c_j(y)\), so Proposition 1 rules out a correct decoder. ∎

The finite-support assumption matters. One question can request a complete finite native table. One field can carry an arbitrarily long exact encoding. A parameterized control “read coordinate \(j\)” can access indefinitely many coordinates even though its interface has finitely many buttons. None of these is the fixed finite-support menu in Proposition 8.

A second useful bound concerns finite reply trees. If a protocol has at most \(L\) terminal transcripts, and its target family has \(L+1\) worlds with pairwise disjoint acceptable-action sets, some two worlds reach the same transcript. No action at that leaf is acceptable in both. This follows directly from the pigeonhole principle and Theorem 2. The bound concerns reply capacity; it does not apply to an unrestricted free-text answer merely because the prompt was one question.

For a familiar comparison vocabulary, state the actual invariance. If every primitive comparison is constant on an equivalence relation \(\sim\), every expression generated from those comparisons is also constant on \(\sim\), by Proposition 7. A decisive distinction crossing \(\sim\) requires a new primitive native reading or a richer parameterized operation. A claim that “the vocabulary is general” is insufficient; its invariance or its expressive reach must be established.

These are access-based obstructions, not claims about the independently chosen evaluation material. Applying one to that material requires an actual collision certificate: the exact accessible evidence is equal, the eventual required actions differ, and the purported remedy introduces a permitted distinguishing observation. Public identifiers, source text, links, and user-provided cues must be counted among accessible evidence; an omitted column does not establish equality of the full evidence.

## 7. A constructive instrument before an investigator selects a question

The no-question regime needs **generative native operations**, not a list of anticipated uses. A transferable construction is possible for an explicit effective class of subjects.

### 7.1 An explicit sufficient input contract

Suppose the native subject supplies a finite or effectively enumerable many-sorted signature \(\Sigma\). Each operation has declared input sorts and an output sort. Each relation has declared input sorts. The source provides:

- accessible identifiers for native elements of each relevant sort;
- an exact executable evaluator for each declared operation;
- an exact decidable evaluator for each declared relation used as a Boolean test;
- a finite exhaustive enumerator for any sort over which the instrument offers bounded quantification.

The presentation is uniform: symbols, sorts, bindings, accessible value identifiers, and formulas have finite effective encodings; the interface can resolve a declared symbol, check its arity and sorts, and dispatch to its evaluator. Returned values have typed identifiers usable as subsequent arguments. Each quantified domain has an accessible enumerator that terminates and lists exactly its declared elements. Variable bindings and scopes are recorded explicitly. For an effectively enumerable signature, these operations are uniform in the supplied symbol identifier.

These conditions are sufficient obligations, not a decision procedure for checking arbitrary supplied programs. A finite exhaustive table, a mathematical proof, a checked implementation argument, or an explicit conditional assumption must warrant them. Failure to establish an obligation leaves applicability unresolved; it does not by itself prove an access obstruction. A general test for termination of arbitrary proposed evaluators would contradict the halting argument in Section 3.

For this theorem, operations are total on their declared input sorts. An extension for partial operations needs a decidable domain predicate and a result labelled “outside the domain,” distinct from a native value. To extend the theorem, either restrict expressions to applications certified to satisfy their domains, or specify a totalized semantics that propagates the out-of-domain result. Merely checking sorts does not make an undefined term a Boolean-valued test. If evaluation can remain unresolved, the reach claim must be restricted accordingly.

Identity, structural equality, an isomorphism relation, and membership are different relations. Only those supplied with an exact evaluator belong to the decidable relation list. A default equality button must name which one it evaluates.

### 7.2 Draw and implement these affordances

Before any question is selected, the designer can construct the following interface directly from the native signature.

1. **Select a native element or bind a variable.** Show its sort and source identifier. A finite initial excerpt is labelled as an excerpt; a selector can request any element available under the access contract.
2. **Apply a named native operation to selected arguments.** Create a distinct calculation record. Draw argument edges with their argument positions, the exact operation symbol, and the evaluated result. Preserve links to all arguments.
3. **Evaluate a named native relation.** Preserve the argument tuple and the exact relation name beside the Boolean result. Boolean negation and conjunction can be applied to earlier tests.
4. **Quantify over a declared finite sort or finite selected domain.** Show the domain used. An existential result preserves a witness; a universal failure preserves a counterexample; an exhaustive success records the complete checked domain or a replayable enumeration certificate.
5. **Pin and revisit expressions.** Permit two or more evaluations to remain visible, substitute a different binding, and replay the same expression. Every comparison records its native relation rather than treating visual proximity as equality.
6. **Expose the boundary.** An expression outside the evaluator's language remains an explicitly unevaluated proposal. A new primitive observation can be added through a named extension with its own source and readback rule. The extension is recorded as a revision, not attributed retrospectively to the original instrument.

The expression marks form a directed acyclic graph of calculation records. A repeated native value may be labelled as equal under a declared relation; it does not require merging distinct calculation records. The drawing thus preserves both denotation and computational provenance.

The initial layout can follow sorts, native relation arity, operation dependency, or an ordinary domain convention. These choices justify correct placement and recovery of native facts. They do not predict which topic will interest the investigator. If the layout is chosen for a space or interaction cost, state that cost and the alternatives it excluded.

### Theorem 9. Pre-inquiry expressive and readback guarantee

Let \(Q_\Sigma\) be the well-typed formulas formed from native terms, the declared decidable relations, Boolean operations, and quantification over the supplied finite domains. The interface above can be delivered before the investigator chooses any \(\varphi\in Q_\Sigma\). For every such \(\varphi\) and accessible assignment to its free variables, there is a finite interaction route that constructs the expression, evaluates it exactly, and permits exact readback of its value and evaluated native terms.

**Proof.** Proceed by structural induction.

- A variable or native constant is available by selection or binding, and its value is displayed with its native identifier.
- If terms \(t_1,\ldots,t_k\) are constructible and correctly evaluated, the control for \(f\) accepts their values in the declared argument positions. Its exact evaluator returns \(f(t_1,\ldots,t_k)\). The new calculation record and labelled edges permit reconstruction of the term and arguments.
- If the arguments of a declared relation \(R\) are constructible, its exact evaluator returns the truth value of \(R(t_1,\ldots,t_k)\), with the full argument tuple preserved.
- Negation and conjunction return the corresponding Boolean functions of correctly evaluated subformulas. Other finite Boolean connectives are obtained from these.
- For \(\exists v\in D\,\psi(v)\), the declared domain \(D\) is finite. Construct and evaluate \(\psi(d)\) for every \(d\in D\), using the induction hypothesis. Their finite disjunction is the exact existential truth value. A true instance supplies a witness. For \(\forall v\in D\,\psi(v)\), use finite conjunction; a false instance supplies a counterexample. A complete enumeration certifies an exhaustive answer.

Every formula has a finite syntax tree. Every quantifier ranges over a finite domain, and every primitive evaluation terminates by assumption. The constructed interaction route is therefore finite. The record labels, argument positions, variable bindings, and domain declarations give the stated readback by the same induction. No step depends on which formula the investigator later prefers. ∎

This is not “good design means whatever produces discovery.” The operations and guaranteed query class are determined from the native signature before the inquiry. A later route can be checked against that independent contract. The guarantee is expressive reach and exact evaluation, not insight, ease, significance, or a preferred research direction.

Readback of a term recovers its exact typed identifier and derivation. When that identifier denotes an infinite mathematical value, this does not make every fact about that value readable from a finite drawing. Each further native fact still needs its own declared observation or calculation. No uniform efficiency or display-size bound follows from the structural-induction proof.

The investigator can contribute a conjecture, a new comparison, a useful variable binding, a proof, or a question outside \(Q_\Sigma\). These contributions must be credited as such. If an extension is needed to test the chosen question, the original delivery failed to support that step; the revised instrument can still be useful. An extension after the question is not evidence that the original affordances already enabled it.

The construction avoids the finite-menu obstruction through parameterized operations and arbitrarily long finite expressions. It does not avoid an inaccessible native oracle, undecidable native equality, unbounded quantification, or an unavailable domain element. Those are visible applicability boundaries.

## 8. Responding to an independent objection without supplying the answer menu

An objection supplies usable evidence only with a record of what the person saw and did. Preserve the native input or source reference, the exact proposed action, any displayed procedure, the person's exact reply, and the delivery version. Do not initially translate the reply into one of the designer's preferred distinction names.

A minimal workflow is:

1. Ask for a free description or a concrete demonstration if the person can provide one. If this states a stable criterion and the native evidence suffices, use it directly.
2. If the description is insufficient, let the person point to an unacceptable result, choose between actual actions, change the native case, or reject a displayed procedure. Record the event before interpreting it.
3. Derive candidate mathematical interpretations from the actual event and native subject. Preserve the residual uncertainty, using a symbolic family when needed. A finite working list is explicitly nonexhaustive unless a separate argument establishes coverage; finite behavior does not make all possible criteria enumerable.
4. For each interpretation, derive which native predicates, identities, or operation traces a correct action would require. Check whether the existing drawing permits those readbacks.
5. If the interpretations require conflicting actions on an accessible case, request a contact whose predicted replies separate them. Let the person reject both interpretations or provide a different contrast. If no such contact is available, expose the alternatives and withhold an unconditional default.

This workflow can introduce a comparison that no earlier task menu named. The new comparison comes from a recorded user event plus mathematical reasoning. The ledger must say which part came from the user and which part was first devised by the designer.

### 8.1 Two meanings of the same rejection

A bare “this is wrong” can be consistent with at least the following formally different claims:

\[
\begin{aligned}
H_{\mathrm{result}}:&\quad (a,\tau)\text{ is acceptable iff }a\in G_1(x),\\
H_{\mathrm{procedure}}:&\quad (a,\tau)\text{ is acceptable iff }
a\in G_2(x)\ \text{and}\ \tau\in T_2(x,a).
\end{aligned}
\]

The same rejected display may have \(a\notin G_1(x)\), while under the second interpretation \(a\in G_2(x)\) and \(\tau\notin T_2(x,a)\). The first interpretation requires additional result distinctions; the second requires operation provenance or permitted transition readback. Treating equal terminal results as interchangeable procedures would erase precisely the second distinction.

If an accessible alternative procedure \(\tau'\in T_2(x,a)\) exists, preserving the same \(x\) and \(a\) while showing \(\tau'\) yields a separating test: the first interpretation still rejects, while the second accepts. This is a conditional derivation of an experiment, not a claim that any actual user has either criterion. If the alternative procedure is unavailable, or the user's response is not reliable enough to separate the interpretations, further contact remains necessary.

A combined drawing can show both the result relation and the distinct operation records. It can support both purposes without asserting which one the user holds. If space or interaction constraints make the two displays incompatible, deliver explicitly conditional alternatives. Their incompatibility does not make one purpose mathematically illegitimate.

### 8.2 What a newly observed contrast warrants

Suppose an independently supplied contrast gives native cases \(x,y\) for which the current summary agrees, \(s(x)=s(y)\), but the required acceptable actions are disjoint. Proposition 1 and Theorem 2 prove that the current summary is insufficient for that use. A proposed new reading \(r\) with \(r(x)\ne r(y)\) repairs this particular collision when drawn as \((s,r)\).

It does **not** follow that \((s,r)\) suffices on every new case. That stronger statement requires a criterion \(c\) and a proved factorization \(c=g\circ(s,r)\) on the declared domain, or an appropriately limited empirical claim. An independent fresh-case success tests the proposed generalization; it does not prove it for an unrestricted mathematical family.

### 8.3 Deriving the new marks has an honest limit

**Lemma A. Finite behavior does not identify an unrestricted criterion.** Let \(X\) be infinite. Suppose contact has supplied a Boolean required action on a finite set \(F\subseteq X\). For every \(z\notin F\), there are two criteria \(c_0,c_1:X\to\{0,1\}\) agreeing with all that contact and requiring different actions at \(z\).

**Proof.** Give both criteria the observed values on \(F\) and value 0 on \(X\setminus(F\cup\{z\})\). Set \(c_0(z)=0\) and \(c_1(z)=1\). The observed actions agree, and the actions at \(z\) differ. ∎

The lemma concerns evidence obtained so far. If asking about \(z\) is permitted, the criteria are not equivalent under all possible contact. If only the recorded cases are available for contact, they are. Further finite examples still do not identify an unrestricted Boolean criterion on an infinite domain. A stable structural restriction on the criterion, a general description, or continued case-specific contact is needed.

Thus no method can take only arbitrary finite accept/reject labels and guarantee the unique native relation that the person intended. Merely renaming the labels as a new visual feature would hide this missing inference. The method instead produces one of two concrete next steps: obtain a native explanation or witness through open contact, or let a designer derive a candidate relation mathematically and credit that invention explicitly. If neither is available, the output is the exact conflict and an access request, not a claimed general redesign.

Once a candidate relation is supported, construction of its marks need not depend on a preexisting menu naming it. Use a **native certificate**: a finite derivation whose premises are accessible source facts, whose inference rules are checked, and whose concluding judgement states the new distinction. The mathematical derivation may introduce a definition absent from the initial view. Record that definition, its author, and the time of its introduction.

The following mapping is fixed before the particular distinction is known:

| Native certificate step | Marks derived from it |
|---|---|
| Apply an operation to an ordered argument tuple. | A distinct calculation record with argument-position edges, operation name, and result. |
| Establish identity or a specified equivalence between two terms. | Both term derivations and an explicitly labelled identity or equivalence relation; do not merge record identifiers. |
| Supply \(z\) witnessing \(\exists z\,R(x,z)\). | The native identifier of \(z\), the exact tuple satisfying \(R\), and its source or derivation. |
| Supply a counterexample to a universal assertion. | The counterexample's native values and the failed predicate with its actual argument roles. |
| Establish a finite exhaustive assertion. | The domain declaration and a replayable enumeration linked to its result. |
| Prove a statement over an infinite domain. | The quantified statement and its finite proof certificate; never substitute a finite sample table for the quantifier. |
| Require a particular procedure or a relation between procedures. | Distinct transition records, ordered steps, and the exact procedure relation, even when final native values agree. |

**Lemma B. Certificate-to-mark readback.** Assume a finite acyclic native derivation has warranted premises and inference rules sound for the stated native semantics, and that each application of those rules has been checked. Create one marked record per derivation step, label it with the complete native judgement and inference rule, and draw each premise reference with its argument or premise role. Then a reader can recover the derivation and its concluding judgement exactly. If the conclusion states \(r(x)\ne r(y)\), the resulting marks exhibit a certified separator for that pair.

**Proof.** Order the finite acyclic derivation so each premise precedes the step that uses it. The first records recover their stated source premises. At each subsequent record, the labelled incoming references recover the exact premises in their declared roles, and the record gives the inference rule and conclusion. Induction recovers every judgement and inference, including the final one. Checked rules preserve truth from the checked premises, so the recovered separator is valid. ∎

This construction does not choose \(r\) by assuming a task grammar that already names it. It translates a newly supplied or newly derived native distinction into explicit, verifiable marks. Its limit is also explicit: generating a useful mathematical definition or proof is an investigator's, user's, or designer's contribution; the certificate renderer does not make that discovery. For a general action claim, append the proved factorization through the revised readings, not merely a proof that the observed pair differs.

## 9. Legitimate incompatible purposes and ordinary methods

### Proposition 10. No purpose-independent interest optimum follows

Suppose the designer must choose an inquiry from \(\{q_1,q_2\}\), and the available evidence is compatible with two preference functions satisfying

\[
U_1(q_1)>U_1(q_2),\qquad U_2(q_2)>U_2(q_1).
\]

Then choosing from this two-element set cannot be guaranteed optimal under both preferences.

**Proof.** Choosing \(q_1\) fails optimality under \(U_2\); choosing \(q_2\) fails under \(U_1\). A random choice assigning positive probability to either nonpreferred inquiry cannot guarantee optimality under the corresponding preference. ∎

For a general permitted set \(Q\) and preference family \(\mathcal U\), a deterministic choice is guaranteed optimal under every compatible preference exactly when it belongs to \(\bigcap_{U\in\mathcal U}\operatorname{argmax}_{q\in Q}U(q)\). This follows from the definition of each argmax. An empty intersection rules out such a choice. The two inequalities above alone would not exclude a third inquiry maximizing both preferences, so the two-choice restriction is essential to that example.

This does not prevent offering both inquiries or a generative instrument. It prevents describing one selection as universally preferred. A constrained design can expose a frontier of alternatives—such as different query coverage, space, and interaction cost—without combining those criteria into invented universal weights.

Three baselines must receive the same native information and permissible contact.

| Baseline | When it already suffices | What a diagram must establish beyond it |
|---|---|---|
| Direct asking | A free reply or demonstration supplies a reliable criterion that distinguishes the residual action alternatives. | A useful contribution after that contact, or an independently evidenced contact failure that its affordances address. |
| Ordinary depiction or complete table | Its specified readback already determines the required action, or supports the investigator's chosen native calculation. | An actual route, error, or effort difference under equal information; it cannot claim to create extra native facts. |
| Symbolic exploration | The reader can express and evaluate the chosen question from the same native data and operation access. | Which graphical affordance enabled an observed route or reduced a stated cost; mere availability of a result in both forms proves no advantage. |

“No selected question” does not make asking useless. Discussion can help an investigator choose a question. The correct comparison records what that discussion supplied and whether the graphical instrument contributed anything additional. Likewise, an unstated criterion that becomes clear in one ordinary exchange needs no elaborate elicitation apparatus.

## 10. A rule another designer can apply before the eventual use

The following workflow specifies a concrete delivery when its construction obligations are established, and a certified obstruction when its impossibility obligations are established. If neither is established, deliver the supported partial view and record the unresolved obligation or required evidence. The workflow is not a total algorithm for deciding all-access equivalence, discovering a criterion, or verifying arbitrary native evaluators. It does not require the eventual question to be included in a designer-supplied task list.

### Step 1: Write a native contract

Specify the native sorts, element identities, relation tuples, operations, domain restrictions, and equality relations. List exactly what source data and operations each participant can access. State whether a source reference opens further data or is merely a name. Name the finite, symbolic, or oracle access budget.

### Step 2: Distinguish the two regimes

Record whether there is evidence of an existing action criterion or whether question selection has not occurred. If the criterion may change during contact, record each change rather than treating all replies as measurements of one fixed hidden value.

### Step 3: Deliver the supported native drawing

Draw a complete finite native view when feasible, or a labelled partial view with exact selection and source-extension controls. State mark denotations and provide readback procedures. Keep unqueried, false, out-of-domain, and unresolved evaluations distinct.

For the no-question regime, add the generative operation interface of Section 7 when its assumptions hold. Freeze the available controls, native query grammar, and readback tests before an independent investigator chooses an inquiry. A native picture alone is enough when its ordinary use already supplies the needed operations.

### Step 4: Obtain contact appropriate to the regime

For an unstated criterion, first allow free description and demonstration. Then use independently supplied choices, contrasts, or rejections. Preserve raw contact before proposing a mathematical interpretation. For an investigator without a question, invite selection or construction of a question without handing over a list whose decisive member was selected by the designer.

### Step 5: Seek a warranted design difference

For an existing criterion, ask whether the current evidence classes have common acceptable actions. Produce a collision certificate when they do not. For a not-yet-selected question, prove the reach of the native grammar; do not manufacture a task-success claim. After selection, trace which existing controls actually enabled the route.

### Step 6: Resolve or display residual ambiguity

If the remaining interpretations disagree about action, identify a permitted separating contact or native query. State why its replies separate the alternatives. If no unique least experiment exists, give the incomparable alternatives and any external cost used to choose one. If no permitted experiment separates the alternatives, retain exact native readback and conditional action branches; do not issue a guaranteed default.

### Step 7: Verify the actual delivery

Use an independent native evaluator or a native derivation to check the displayed values, relation meanings, operation traces, and negative claims. Then test the proposed use on independently chosen fresh material. Record failures and revisions. Give direct asking, ordinary depiction, table, and symbolic controls the same source access and contact allowance. A graphics advantage requires evidence about the actual route or stated cost, not a difference in information supplied.

### Step 8: Issue a scope certificate

The certificate should identify:

- the exact native readback and generated query class;
- the access contract and evidence still unavailable;
- the origin and time of the user's cue, the designer's comparison, and any changed criterion;
- the criterion or acceptance assumptions supporting action recommendations;
- the unresolved action classes and required additional evidence;
- the independent tests and the narrower claims they support;
- the baseline that already suffices, if one does.

### Applicability table

| What a fresh designer can establish | Warranted decision |
|---|---|
| A reliable direct reply supplies the criterion; the ordinary view already has the necessary readback. | Use that reply and view. No special elicitation or graphical redesign is required. |
| No question has been selected; the native signature has exact executable operations and relations. | Deliver the generative instrument and its proved query class before selection. Claim reach and readback, not a predicted discovery. |
| An independent objection contradicts a summary, and a new native predicate separates the observed cases. | Revise the drawing to expose that predicate; state whether general adequacy is proved or only tested. |
| An objection admits result and procedure interpretations with different action consequences. | Preserve both native result distinctions and procedure identity, or deliver conditional alternatives; use a separating contact before choosing a conflicting default. |
| All accessible evidence leaves an action class with empty common intersection. | No guaranteed deterministic autonomous action is possible. Preserve warranted native information and obtain new evidence or leave the action unresolved. |
| Experiments separate worlds in principle but no finite certificate is available for a required conclusion. | Offer exact partial progress and witness-based conclusions; obtain a new certificate channel before claiming finite closure. |
| A finite exhaustive hypothesis and experiment table is warranted. | Compute the optimal policy of Theorem 6 under a stated cost; keep an unmodelled-response branch. |
| A table or symbolic interface preserves all the same native observations and operations. | Treat it as an equal-information baseline. Any graphical benefit needs a separate route or cost observation. |

The empty-intersection statement also applies to a pathwise randomized guarantee. A probability-one guarantee for each fixed world is different when world and action sets are uncountable: the exceptional random outcomes can depend on the world. The disjoint-action obstruction in Section 1.3 remains valid; finite or countable action sets also permit the empty-intersection conclusion. The finite executable policy here has finite action sets. No stronger randomized theorem is asserted.

## 11. Separate verdicts

**Investigator with no question.** The general design decision has a constructive answer on the effective native class in Section 7: deliver a typed native operation instrument before inquiry, prove its expressive reach and readback, and record the investigator's later contribution. The method cannot guarantee an important discovery or select a universally preferred inquiry. If the needed native observation or evaluator is unavailable, the correct deliverable is a partial instrument with an explicit access request. No post-discovery drawing can establish pre-inquiry support.

**User with an unarticulated criterion.** The general decision is governed by evidence classes and common acceptable actions. Actual free descriptions, actions, contrasts, and rejections can refine those classes; an independently scripted purpose cannot be inferred from author-written replies. A native collision can force a new reading, but one contrast does not identify an unrestricted criterion. When alternative interpretations remain action-incompatible on all permitted evidence, further criterion-dependent contact or native information is indispensable. Theorems 2, 4, 5, and 6 say exactly when a decision, a least abstract signal, several incomparable experiments, or a finite optimal contact policy is warranted.

These verdicts permit useful drawings in both regimes while refusing a universal promise that unavailable purpose or native information can be recovered from graphical form alone.
