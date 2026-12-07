# A general native-obligation reduction, with causal proof extraction

## Status and claim

This is a new mathematical argument, not another relation-family compiler. It separates three inputs that the earlier attempts did not jointly formalize:

1. native source semantics and the externally intended use;
2. a constructive native derivation using the information and elementary operations actually available;
3. a fixed graphical realization of those operations.

The result is a **relative general reduction for finitely communicated mathematical work**. It does not require a finite query list, a preselected invariant, a supplied matrix, a supplied answer protocol, or a graphical proof certificate. A native proof can range over an unbounded family of later questions. Native proof invention remains application mathematics. Its effectiveness, observation dependencies and costs are explicit premises, and cannot be inferred merely from an extensional existence theorem.

The independent native class is stated in §1, before the method and its sufficient bound. A brief stays in that class if its native proof is unavailable or its budget is too small. Such a brief does not silently become an inadmissible input. The reduction identifies the remaining mathematical, evidential or preference obligation and supplies the graphical part once that obligation is discharged. It makes no human-learning or human-speed claim without corresponding reader evidence.

The theorem is stronger than compilation of an already supplied protocol in two specific respects. Section 2 derives the answer/history obligations from the source and use, including the missing quantifier dependencies. Sections 3–5 explain the extraction of an executable causal procedure from native proof rules rather than taking a protocol as an input. Section 6 supplies a deliberately conservative realization that needs no undisclosed geometric inspection or cell-location primitive.

## 1. Independent starting remit

A **finitely communicated native commission** has the following data. These concern what the reader is meant to accomplish, not a chosen depiction.

* A native semantics specifies the possible source states and lawful source histories. The mathematics may use infinite sets, real numbers, axioms or models. The observations, messages and actions that can actually be exchanged have finite names over an agreed finite alphabet. A non-finitely-named value can still be accessed by a sequence of finite observations, such as rational bounds.
* The source contract specifies the available initial evidence; who receives it; observation and action permissions; the times when each operation is available; and the native meaning of each possible reply. Actual effects are distinguished from hypothetical effects. Costs of the source operations and data transfer are stated or remain explicit evidence obligations.
* The intended use specifies what an acceptable native answer, construction, justification, action or finite session would establish. The specification can be a parameterized mathematical statement. It need not be a finite table. An open exploration can instead promise the ability to state and test later native conjectures drawn from a declared description language; it need not promise that a particular conjecture will be discovered.
* The reader knows the native names and statements being used, or a priced instruction supplies that knowledge. At the mathematical level, the reader/device permits finite glyph readings, finite glyph writes, movement to an adjacent worksheet cell, and following the fixed instructions below. The available work surface, work, retention and instruction budgets are fixed independently of the construction. More demanding perceptual or educational requirements need their own evidence.

The finite communication premise does not assert that the entire mathematical subject has a finite encoding. It concerns the evidence that the commissioned session can receive and the answer or action it can produce. A claim to communicate an arbitrary exact real by an unbounded infinite inscription in finite time fails this premise. A claim to communicate a rational interval of a requested width does not.

### Grounding the use

Write the acceptance statement as `A(w,h,o)`. Here `w` denotes a complete native source execution, `h` the actual finite history so far, and `o` the proposed native outcome. This is not permission to invent an arbitrary success predicate. Each clause must be a translation of something the commission actually promises. Examples of the translation, rather than a menu of graphical forms, are:

| Native promise | Native acceptance clause |
|---|---|
| State the actual value of `f` | `o = f(w,h)` |
| Give an error at most `epsilon` | `d(o,f(w,h)) <= epsilon`, with the agreed metric and units |
| Give a possible solution | `o` names a native witness satisfying the specified constraints; this makes no assertion that it is the actual hidden witness |
| State something certain under the evidence | The assertion holds for every source execution compatible with the evidence |
| Choose a witness and answer later questions about that same witness | One existentially selected native witness precedes the later universally quantified questions |
| Perform a lawful change | The performed event has the required precondition, authorized native transition and postcondition; the history records that event |
| Explain a theorem | The output supplies the specifically promised evidence or derivation under agreed native inference rules; isolated true examples do not substitute for its universal claim |
| Support open inquiry | Later native proposals and tests receive the agreed sound feedback; originating a consequential conjecture is a separate outcome if it was also promised |

Source version, calibration, native identity, accuracy, witness scope and actuality are arguments or clauses of this statement whenever they matter to the use. They are not independent graphical inventions.

To check a proposed formalization, instantiate each clause on native cases and ask whether its accepted and rejected outcomes agree with the original promise. A disagreement is substantive: retain the two native readings and a separating case. A missing native proof of equivalence is evidence missing, not permission to choose whichever clause the constructor finds easiest. If the person has not settled the distinction, the question concerns the native outcomes in that separating case, before any drawing is selected. Section 7 gives a precise elicitation result and a precise finite-information limit.

No theorem can recover an unexpressed personal preference from the subject alone. A correct reduction must expose that missing input. It must not silently replace it with a designer's selected success condition.

## 2. Deriving the exact native obligations

### 2.1 Evidence determines the obligation for an unqualified answer

Let `E_h` be the set of complete native source executions that satisfy the source semantics and would produce the actual observation/action history `h` under the permissions in force. An actual logged action restricts `E_h` by that action's true transition relation; a proposed action does not.

Only native evidence and authentic source events restrict the hidden source alternatives. A reader's unverified claim, desired answer or printed assertion is not a new observation proving that claim. Authorized selection binds the newly selected witness variable; it does not identify that selected witness with the hidden actual source. This prevents an output from manufacturing its own warrant by first deleting every source on which it is false.

An asserted actual subject also requires the existence/consistency premise appropriate to that source contract. If `E_h` is empty, the universal formula below is vacuously true; this does not produce an actual subject, an actual event or a selected witness. Those promises retain their native existence clauses. Inconsistent evidence calls for the commissioned inconsistency/qualification response, or a missing consistency-evidence judgment when consistency is unproved. No total consistency decider is assumed. A purely universal theorem over an empty class can of course be vacuously true when that is precisely the intended native claim.

For an unqualified outcome `o`, define

`Safe(h,o)  iff  for every w in E_h, A(w,h,o)`.

This formula is forced by the original use and the available information.

**Proposition 1 (exact answer obligation).** A deterministic responder whose retained information is exactly `h` can soundly return `o` at that point on every permitted source execution if and only if `Safe(h,o)`.

**Proof.** If `Safe(h,o)`, the actual source execution belongs to `E_h`, so its required acceptance clause holds. Conversely, if the clause fails for some `w` in `E_h`, that execution produces the same available history. The responder therefore returns the same `o`, which is unacceptable on `w`. This is a failure on a permitted source, so the responder is not sound. The proof is about the whole information available to the responder: private memory or additional evidence must be included in `h` if it affects the answer. □

The set of presently safe outcomes is therefore the intersection of the native acceptable-outcome sets, not their union. The union describes outcomes that work on at least one possible source. Randomization changes the obligation only if the commission separately specifies a probability distribution or an error-risk criterion; neither is invented by the method.

### 2.2 Timing changes quantifiers

For a hidden bit `b`, the native statement

`for every b, there exists a such that a=b`

has the constructive proof `a=b`. It does **not** supply a no-observation answer procedure. Before observing `b`, the correct obligation is

`there exists an available a such that for every b in {0,1}, a=b`,

which is false. A constructor that extracts `a=b` from the first statement has allowed the hidden source to become an input. This is a concrete failed premise of unrestricted "native proof implies usable procedure" arguments.

The correction is not a graphical trick. Assign every computational variable to the phase and actor at which its name becomes available. Variables denoting hidden source executions appear only in correctness propositions. They are never read by the extracted computation.

Likewise, "select one witness now and answer later questions about it" requires

`exists selected w. for every later q. answer_about(w,q)`.

The weaker statement

`for every later q. exists w. answer_about(w,q)`

permits a different native witness for each question. The former quantifier order comes from the word "same" in the native commission; it is not chosen by the renderer.

### 2.3 Observations, later questions and actions

At a legal observation command `a`, let `Reply(h,a)` be its possible native replies and let `h:a:r` denote the history after the actual reply `r`. The obligation for taking that observation is a continuation for **every** legal `r`, using only the subsequently available name of `r`. It is not a continuation for the reply that happened to appear during the maker's example.

A later user question is also a universally quantified received input. The question grammar may have unbounded parameters. The method does not replace it by a finite test set.

A source-changing action has a precondition and a native transition relation. The next proof context uses the returned source version and its authentic event record. A fact about an earlier version remains a historical fact. It becomes a current fact only through a proved transport along the actual transition.

These rules generate the answer/history contract directly from the source and promised work. They determine which distinctions must survive encoding: differences that can change one of these acceptance clauses cannot be silently identified. A particular algorithm may prove that some distinctions are irrelevant to all future promised uses and discard them. That is then an explicit native sufficiency lemma.

### 2.4 Multiple views require a joint obligation

If outcomes `o_1,...,o_k` must refer to one selected witness `z`, derive

`exists z. all_j R_j(z,o_j)`.

Do not derive `all_j exists z_j. R_j(z_j,o_j)` unless independent witnesses are the promised meaning. If successive actions must be one actual path, derive a single history with adjacent states linked by the actual logged transitions. Pairwise endpoint compatibility is insufficient.

This is the general origin of the cross-view obligations. The same procedure determines their scope before any views exist. The graphical construction below retains the resulting values and event identities; it does not attempt to repair separately chosen witnesses after rendering.

## 3. A native proof discipline that actually permits extraction

Use a constructive proof language with finite products, finite sums, natural numbers, finite strings, dependent witness pairs, functions, induction and well-founded recursion. Native propositions can quantify over arbitrary mathematical source values. The crucial discipline is a separation between two contexts:

* **available data:** finite names received lawfully, constructed values, retained commitments and authentic event identifiers;
* **logical parameters:** hidden source executions, mathematical values used only in proofs, and erased correctness arguments.

A logical parameter cannot determine an extracted bit, case choice, address or source command. It may appear in a proposition proving the meaning of an available value. An induction or case split on a logical parameter is allowed to prove an erased proposition; it cannot manufacture a computational branch that the reader cannot execute.

For example, a native observation can have the following mathematical interface:

`observe a : Effect (replyName, proofThatReplyHasTheStatedNativeMeaning)`.

The effect is issued only when its permission and timing preconditions have been proved. Its returned name is available data; its correctness argument is a logical fact. `Effect` denotes the sequential source interaction explicitly specified by the contract. It is not an oracle for arbitrary native propositions.

### What is supplied by a native lemma

A purely logical lemma can be used to prove correctness without an execution cost. Its **acquisition, proof checking and use during preparation** still have their actual preparation costs. If a lemma supplies a computed value, a decidable case distinction, a selected witness or an observation, it must additionally supply its finite algorithm/effect implementation and execution bound. "Choose a smallest solution" has no zero-cost computational content merely because a smallest solution exists.

Classical reasoning can establish a fixed theorem that the maker then communicates as a fixed answer, if this matches the use. It cannot by itself implement every future decision in a parameterized classical existence statement. Constructive witness production and truth-only assertions are different native promises.

### The extraction rules

The extraction algorithm follows the proof tree. Its clauses are fixed:

| Native proof rule | Extracted computation |
|---|---|
| Introduce a witness | Compute the witness expression, retain its finite name, erase only its correctness proof |
| Prove a conjunction whose evidence is required | Compute its two evidence values in the declared order and retain both |
| Eliminate such a conjunction | Read the specified retained field; do not rerun either producer |
| Choose a disjunct | Emit its finite tag and compute its evidence |
| Use a proved decidable disjunction | Run its decision implementation once and branch on the returned tag |
| Introduce a universal claim about a later question | Make a procedure whose input is the later received question name |
| Apply that claim | Transfer the actual question name and run that procedure |
| Eliminate an existential witness | Bind the one produced witness name; uses of that bound variable refer to that name |
| Induct on an available natural number/list | Run its base case and the indicated number of successor/list cases |
| Use well-founded recursion | Run the recursive calls specified by the constructive step; the well-founded proof establishes termination and does not add an oracle |
| Receive or observe | Issue the lawful finite request and continue with the actual finite reply |
| Change the source | Issue the authorized action and continue with its returned version/event evidence |
| Prove an erased proposition | Produce no reader computation; preserve its role in the correctness proof |

Constants and native operations used in these clauses are either literal constructors over the finite coding alphabet or realized source axioms. A name such as "read the useful invariant" cannot be inserted as a new primitive without its algorithm, lawful access and cost.

The operational language can be compiled to a finite-state, finite-alphabet tape machine with external request/reply states. There is no effectiveness claim based solely on arbitrary set-theoretic functions. To make the construction explicit, represent algebraic data by tagged, length-delimited finite strings. Pair construction copies the two delimited strings and their tags; projection scans the delimiters and copies the selected field; sum elimination reads the finite tag; application stores a finite code address and the finite argument names in an environment; and a call stores a return address on a stack. Each scan, tag read, symbol copy and stack update is a finite local tape routine. The proof is finite, so its instruction labels and constructor tags are finite. A recursion call uses the same instructions with a new finite stack frame. These conventions specify an interpreter algorithm, and every interpreter transition reads/writes a finite alphabet symbol and moves a tape head by at most one position. Its finite transition table is effective from the proof and the realized primitive tables. Arbitrary native arithmetic is carried out by its supplied bit-level routine; it is not one interpreter step.

For a multi-tape implementation, serialize tape contents with separators and head tags on one tape. To simulate a transition, scan the serialized used region to obtain each tagged symbol, retain their fixed finite tuple in the controller, scan again to perform the writes and move tags, and extend the delimited region by one blank position when needed. This gives a concrete single-tape realization. Its scans, extension shifts and head tags are counted. Alternatively, keep the multi-tape count and give each tape its own marked strip in §6. No unit-cost random access is assumed.

The native derivation, its elaboration, the finite compiler and its costs are application/preparation work. A proof can be supplied or found by native mathematics; no enumeration of designs or of accepted graphical certificates is needed by the extraction algorithm.

## 4. Extraction theorem

**Theorem 2 (native soundness, causality and identity).** Let a commission satisfy §1. Derive its obligations as in §2. Suppose a finite constructive derivation discharges those obligations using the discipline and realized axioms of §3. Then the extraction algorithm produces a finite program such that, for every legal native source execution and every legal sequence of later questions:

1. every requested observation/action is permitted at the time it is issued;
2. each completed answer satisfies the original native acceptance statement;
3. the program's next operation depends only on initial available data and actual previously received replies;
4. each retained-witness assertion uses the same bound native witness unless an explicit new selection was authorized;
5. each claimed actual source event is obtained from an actual effect and occurs in the recorded order;
6. every finite requested computation terminates when its derivation supplies the corresponding induction/well-foundedness proof.

**Proof.** Induct on the finite derivation, with a simultaneous relation between an available name and its native denotation, and between the extracted tape/stack and the proof's available-variable environment.

For a literal witness, the coding relation and the native witness proof establish its acceptance clause. For a realized native operation, the operation's realization theorem preserves the relation and discharges its precondition. Product and sum constructors preserve the corresponding native conjunction or disjunction; projections and branches use the exact retained names related by the induction hypothesis. Function introduction records only available free variables; application uses the actual received argument. Thus a hidden logical parameter is never a computational argument. Existential elimination binds the produced name once, so every later use of that variable has the same denotation. Copying that finite name does not perform a second existential selection.

For an observation, the effect contract supplies a reply related to the actual source; the proof has a valid continuation for each legal reply. Apply the induction hypothesis to the received reply. For a source action, the effect contract likewise supplies the actual native transition and event identity; the continuation is typed at the returned version. These cases preserve legality, causality and the actual-event order. An erased proof has no operational branch and cannot violate those properties.

Induction on an available finite value supplies termination of its finite loop. Well-founded recursion supplies termination because every actual recursive call follows the proved well-founded relation. The program uses only the constructive call and data expressions; the termination argument does not expose a hidden world value. These cases also preserve the environment relation at each call and return.

At a completed response, the derived `Safe` obligation holds. Proposition 1 then gives the original acceptance clause for the actual source. Iterating the argument over later questions establishes the claim for every finite session prefix. An infinite offered interaction is not claimed to finish in finite total time; each promised reply has its own termination and resource obligation. □

### What the theorem does not assume

The input native proof is not a graphical certificate and need not mention coordinates, layouts, drawings or perception. Its goal is the acceptance clause of the original use, under the available information. Its proof may discover a useful invariant, algebraic reduction, sufficient statistic, recurrence, coupling or correspondence. That is identifiable native mathematics. Once the proof is obtained, the next sections leave no additional graphical adapter to invent.

The theorem also does not equate an arbitrary extensional theorem with a lawful constructive proof. The hidden-bit counterexample in §2.2 falsifies that stronger inference. The available/logical-context separation is the correction.

## 5. Cost extraction, without free copying or arithmetic

Fix the finite machine alphabet and source interface before evaluating a native derivation. Compile each realized primitive to explicit local tape/effect instructions. Annotate a derivation by:

* compiled controller size `Q` and alphabet size `g`;
* the number `t(x,h)` of local machine transitions on the promised input/history class;
* the maximum live tape extent `s(x,h)`, including source/query names, stacks, retained witnesses, identifiers and output;
* the sequence of external source effects, including every transferred symbol;
* the native input/output normalization and teaching costs.

These are properties of the native computation and its encoding. They contain no mark coordinates or unexplained perceptual operation.

The composition rules add the actual costs of string construction, argument transfer, frame handling, control and return. A sequential composition has the sum of its component transition counts plus those explicit interpreter transitions; a branch uses the decision cost plus the maximum of the admitted branch costs for a worst-case bound; a finite loop sums its body and explicit loop-control costs over its native bound. A recursive proof supplies its cost recurrence on exactly the same well-founded relation. If no finite uniform bound for a requested input family has been established, retain that as a native resource-proof obligation; do not substitute the time observed on a few examples.

One may instead execute an explicit interpreter and count every local transition, then prove a bound on that count. This avoids assigning fictional unit costs to high-level proof rules. Native correctness and cost can use different erased lemmas, but both must cover the full declared native family.

No total cost-bound finder is promised. The required bound is ordinary native complexity mathematics once the elementary interface is fixed. A high cost bound does not prove that every different algorithm is expensive.

A surface fixed before later questions requires a bound `s` uniform over the promised later questions. A bound depending on a question not yet received cannot silently determine the earlier sheet size. A family of sheets indexed by an input-size bound is permitted only when that bound is available at preparation. Later extension is a different explicit permission, with its ruling/initialization/location costs. The implementation below allocates one fixed tape and reports a boundary fault on an attempted move beyond it. Its unbounded-query example needs four literal bits for every query, so it has a genuine uniform space bound.

## 6. A fixed graphical realization with no hidden locating operation

This intentionally conservative realization establishes the remaining graphical implication. It is not claimed to be the fastest or clearest depiction for a human.

### 6.1 Actual graphical primitives

The stipulated reader can:

1. distinguish one symbol in a fixed finite glyph alphabet at the current cell;
2. replace a writable symbol by one of those glyphs;
3. move attention or a visible token to an adjacent grid cell;
4. retain a fixed finite control state and a fixed finite tuple of glyphs while following the instruction card.

Each primitive has an independently given cost. Let `c` bound their charged work and let `tau` be the cost of learning the fixed instruction card plus any required native naming convention. If this premise is not true of the actual reader, the theorem has not established a usable implementation for that reader. A human-performance assertion requires measured support; a formal reader model can stipulate it.

### 6.2 Layout and reading rule

The executable target has one binary tape and these scalar instructions: write a literal bit; move the tape head one position; branch on its current bit; receive one bit from a named native port and branch; emit a literal/current bit to a named port; halt. Finite-alphabet routines are first encoded as binary routines, with the resulting transitions and space included in `t,s`. A structured native program uses only sequencing, conditionals and while loops over these instructions. `native_bit_compiler.py` constructs its finite controller by allocating a state per scalar instruction and connecting each control exit to its continuation. A while guard's one-exit points to its compiled body and its zero-exit to its continuation; the body's continuation is the guard. This is a complete implemented compiler, not a high-level arithmetic interpreter.

Number its `Q` states from zero. The following are exact **microcell** coordinates, used by the renderer. Let `a` be at least eight and at least the longest full printed state/action label (including its optional numeric label). Put `m=a+5`. For state `q`, use row `y_q=3q+1`. Its inset-square state rail is at `(1,y_q)`, its literal action label begins at `(3,y_q)`, and a unique double-bar shape is at `(m-1,y_q)`. The current state has a blue disk in its rail square. The double bar and rail square are vector shapes, distinct from all literal text; arbitrary native port names cannot masquerade as them.

Successor column `j` has its branch slot at `(m+3j,y_q)` and its vertical route at `x=m+3j+1`. A slot is blank if no branch goes to `j`; otherwise it bears `*`, `0`, `1`, or `B` (both binary branches). On that vertical route, at every row `0 <= y < 3Q`, print `v` if `y<3j+1`, `^` if `y>3j+1`, and `<` if `y=3j+1`. Thus a selected column routes to exactly its same-index state row. Horizontal branch-slot scans and vertical arrow reads use distinct microcells. The reader never compares numeric state labels.

After executing the current row's literal action, retain its branch tag (`0/1` or `*`). Return to the state disk, erase the disk while leaving its rail square, and scan right **by glyph inspection** until the double-bar shape. Move one microcell right to the first branch slot. Inspect successive slots, using three adjacent moves between slots, until the matching tag is found. Move one microcell right and follow the vertical arrows until `<`. Then inspect/move left until the inset-square rail is reached, and place the state disk there. These are exactly the rules implemented by `trace_route` and the complete glyph-level replay `run_worksheet`; neither route requires an unpriced numeric coordinate test.

The tape bit cells are `(3+2i,3Q+3)` for `0<=i<s`. A separate row below them has the unique blue diamond for the head and a dot for every unselected tape position. The head therefore moves two adjacent microcells for one native bit position. The bit is one cell above its marker. The printed end of the allocated tape is a boundary, not a supply of free extra cells. The native legend and fixed instruction card follow below it. Native names, retained witness names and event/source identifiers occupy actual encoded tape cells; they are not semantic pointers supplied outside the space count.

Let the combined instruction card and native legend have `ell` lines, each of length at most `L`. The exact rectangle used by the implementation is

`W = max(m+3Q+2, 2s+8, L+4)`,

`H = 3Q+8+ell`,

`N = W*H`.

Every label ends before the double-bar column; branch slots and their route lanes are distinct; the final control row precedes the tape; and all legend lines fit by definition of `L,ell`. Thus these coordinates prove physical fit in the ruled `W` by `H` rectangle. A separately justified glyph pitch converts it to actual dimensions. If the available surface cannot hold that rectangle, this construction fails that surface budget. No task-impossibility inference follows.

Marker location uses a full physical scan. First follow the outside frame to its upper-left corner, then traverse the rectangle in serpentine order until the uniquely shaped disk/diamond is read. Rehoming, boundary checks, inspected cells and adjacent moves are charged. A conservative bound is `6N` actions for one such search: at most `2(W+H)<=2N` for rehoming, and at most `4N` for the scan and row turns. There are at most three searches per scalar instruction (state, head when needed, state again). Reading the action is at most `2N`; the branch scan, vertical route and leftward return together are at most `4N`; literal symbol/token writes and the adjacent tape move are at most `N`. Thus `32N` primitive actions per scalar instruction has slack beyond the summed `25N` bound. The same bound also covers a halt instruction; initialization/status can be charged as one further block. External port effects have their separately justified native costs, and message formatting/semantic readback is charged unless already included in the scalar program.

Thus a complete sufficient reader-work bound is

`R = tau + 32*c*N*(t+1) + C_input + C_output + sum(actual external-effect costs)`.

The retained work surface has `N` glyph cells, with the `s` tape cells and constant marker tracks available for writing. Teaching, surface, work, retention and external access are separate coordinates of the resource vector. An observed wall-clock time cannot be substituted for `c` or `tau` without reader evidence.

### 6.3 Complete preparation cost

Preparation is

`C_native_formalization + C_native_proof + C_realized_lemma_acquisition`

`+ C_proof_check_and_extraction + C_machine_compilation + C_layout_and_print`

`+ C_source_preparation + C_native_instruction_preparation`.

Every term denotes actual work, not an oracle count. The finite compiler and layout have effective outputs; one can charge their actual elementary execution traces or establish independent bounds. Printing includes all ruled cells, labels and instructions that the physical medium charges. A compact source law is not treated as a preexpanded table without charging its expansion.

**Theorem 3 (composed graphical construction).** Under the native premises of Theorem 2, the compiled counts/bounds of §5 and the independently justified primitive interface of §6.1, the fixed construction of §6.2 realizes the original commissioned work with the resource vector just stated. If the original budgets dominate that vector, no further graphical invention is needed.

**Proof.** Relate the tape symbols and both visible markers to the machine's tape, head and control state. Each displayed transition has exactly the machine's symbol-conditioned write, movement and successor. The explicit reading routine therefore preserves this relation for one transition. Source effects use the same actual event channel. Induction gives the machine's complete trace and outputs. Theorem 2 supplies their native legality and adequacy. The raster and route bounds price all location and control movements; the declared external and native I/O terms price all other charged work. The layout formula bounds the actual ruled rectangle, including blank routing space. □

The spatial contribution is explicit: route incidence determines the successor state, tape adjacency determines the next inspected cell, and retained field positions determine which finite names are used. The theorem claims completion within resources, not a speedup over an equally explicit symbolic machine. If the symbolic alternative is simpler at an exact resource tie, the commission can retain it. No theorem of universal visual superiority is needed.

## 7. Rival interpretations and unsettled purposes

### Finite native clarification theorem

Suppose there are `m` candidate readings of the native promise. They concern native outcomes, not candidate pictures. Suppose each pair not yet extensionally identified has an obtainable native case and proposed outcome on which their judgments differ. A clarification asks the owner for the intended native judgment on such a case and discards readings inconsistent with the reply.

If the owner's judgments agree with at least one candidate, at most `m-1` such binary questions isolate one extensional reading or a class of readings that agree on every promised native case. Each question eliminates at least one candidate and never eliminates the agreed reading. The costs are the actual separating-case proofs, question presentation and owner responses. If the owner rejects the candidate set, add the new native distinction and restart the stated bound for the expanded set; do not claim that the original finite theorem covers every possible preference.

The method is usable without knowing a graphical solution: the compared items are values, witnesses, histories, errors or native actions. After clarification, the selected clauses feed §2 and the remainder is fixed.

### Why unrestricted finite elicitation is impossible

Let the unsettled purpose be an arbitrary Boolean judgment `p(n)` on each natural-numbered native outcome, with clarification revealing one value at a time. After any finite clarification transcript, choose an unasked index `n`. Two purposes agree on all elicited answers and differ at `n`. A designer cannot identify which purpose the person has from that transcript. This is an information limit under the stated preference-access rule, not a failed synthesis run.

The positive capability under the same conditions is exact on the questions already settled and explicitly qualified elsewhere: retain the elicited judgments and request a judgment when an unasked native case becomes relevant. If the person supplies a finite mathematical rule for `p`, that is an independently meaningful new premise and feeds the same reduction. If the commission instead insists on full identification before any later case under only finitely many point queries, that commission cannot be met.

This result does not establish that any actual person's purpose is arbitrary in that sense. It specifies the premise and the relevant strategy class. Missing evidence about the person's rule remains missing evidence.

## 8. Why this reaches beyond a supplied-protocol theorem

The original need determines the acceptance clauses, variables, scopes, versions and permitted source events. Section 2 gives the uniformly correct answer obligation. Section 3 gives proof rules over those native statements and source events. Theorem 2 extracts a procedure without graphical choices. Theorem 3 finishes the graphical implementation and full cost composition. The procedure need not be supplied before the original native brief is considered.

The reach is established structurally, not by counting successful example families. Every finite mathematical communication from the remit has an actual finite input/effect/output history; the source semantics determines compatibility of those histories; and the use determines acceptance of the native outcomes. Proposition 1 is necessary and sufficient for each completion point. Later inputs, observations, witness commitments and actions are handled by their actual quantifier/event dependencies, regardless of the mathematical domain. An unbounded parameterized query family is a universal procedure obligation, not an exponentially expanded list.

This argument does **not** automatically establish a usable source encoding, a correct interpretation of an unresolved personal interest, a constructive proof of every true mathematical statement, or a performance claim about a person. It identifies those obligations without requiring their solutions to be graphical. A future application can fail an information premise, need a new mathematical lemma, need native proof/complexity work, need reader evidence, or need an independent preference. It does not need another human to choose mark units, invent a layout, define cross-view identity or provide an unimplemented geometric primitive once the theorem's premises have been supplied.

There is an additional useful converse within the stipulated elementary reader model. Start with a **finitely described effective graphical policy valid over the entire promised input family**, not merely one successful finite trace. Encode its glyph values, attention position, tokens and permitted source events. Reading/writing a glyph and moving to a neighboring cell are effective finite-state operations on that encoding. Compose the effective maker, policy and native readback. This gives a lawful causal native answering procedure over the same original interaction: the source can influence it only through its permitted events. Any native correctness proof of that policy establishes the corresponding obligations in §2. This converse does not preserve the best possible cost and does not provide an automatic correctness proof. It establishes that the reduction's computability condition is not an arbitrary restriction to a catalogue of pictures within this reader model. Merely encoding one finite successful trace would not establish this claim about an unbounded input family.

The restriction to the declared primitive model matters. An additional perceptual capability can make a different figure faster; it cannot be counted as a zero-cost native oracle. Its realization and reader evidence become explicit inputs. No universal minimality claim follows from the conservative rectangle or work bound above.

## 9. Stopping and reopening

For a particular commission, stop successfully when:

1. the acceptance clauses cover the original promised native use and unresolved choices have been settled or qualified as agreed;
2. the lawful constructive derivation proves those clauses for every promised case and preserves the required identities/history;
3. the elementary implementation and native source effects are realized;
4. the composed preparation, instruction, surface, execution and retention bounds fit the independent budgets;
5. any separately promised human-performance or learning condition has the required evidence.

If an incompatible pair of source executions has the same complete available observation history and disjoint acceptable-outcome sets, Proposition 1 proves the corresponding information limit. It also identifies a useful alternative: obtain an observation that separates that pair, or obtain authorization for an outcome accepted on both, such as a stated set of alternatives. The existence and availability of that observation/qualification are native questions; the method does not assume them.

If only the proof or bound is absent, report that missing native obligation. If this construction exceeds the budget, report that construction's bound and preserve the search for another native derivation or a proved lower bound. If a new question, new source version, new identity requirement or new resource condition changes the original acceptance clauses, rederive the affected obligation. It does not retrospectively invalidate a figure that finished its previous commission.

## 10. Evidence status

This file supplies a proposed mathematical reduction and its proofs. It is not an independent reader trial, an implementation of a general proof assistant, or evidence that a particular human can use the conservative worksheet at the stipulated cost. Its main new repair is the uniformity discipline: hidden source variables cannot become computational arguments. That repair is required even when every native extensional formula has a short constructive proof.

The concrete claims to review are the native grounding/equivalence of the acceptance clauses, the proof extraction discipline and its causal/identity induction, and the explicit fixed realization/cost bound. Success on additional native examples would test the use of this account; it would not substitute for those general arguments.
