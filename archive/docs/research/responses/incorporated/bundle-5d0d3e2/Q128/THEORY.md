# Q128-06 — Coverage before choosing views, comparisons, or persistence rules

## 1. The decision proved here

There is a complete effective construction for **finite grounded operational briefs**, admitted from their original mathematics and accepted native work. Its input is not a list of meaningful diagrams, a preferred comparison, or a continuation policy. It enumerates all admitted native interpretation tables, applies the original constraints, derives exact joint answer relations and native event/report updates, and constructs a complete diagrammatic reader for those relations. The construction covers every later admitted selection and every finite native path, rather than a finite list of examples.

There is no total effective procedure with the same success guarantee for arbitrary finitely described mathematics and arbitrary broad purpose phrases. Missing intended meaning and undecidable native work are separate obstructions. Sections 2 and 13 prove them and state exact repairs. A successful example is not a proof against either obstruction.

The original-input remit and its qualification were fixed before disclosure of fresh material in `METHOD-FREEZE.md` and `METHOD-ADMISSION-ADDENDUM.md`. The direct finite construction and the certified reduction of a nonfinite source are different admission routes. A proof that a continuous source has a finite sufficient operational description is additional mathematics; it must not be described as automatic admission of the continuous equations.

The supplied Q198 result already establishes native behavioral refinement, exact selection updating, compatible-history sets, finite residual memory, presentation equivariance and guaranteed resolving-observation fixed points. Its `Q198-resolution.md`, §§2–6, is preserved in `prior/Q198-complete.zip`. Those results are reused and reproved below to make the combined theorem self-contained. The additional obligation is the exhaustive native-grounding step in §§3–4: why every interpretation permitted by the original brief has a representative before any preferred view, alignment or persistence rule is chosen.

## 2. What must be supplied or clarified in native terms

A source can specify exactly one fixed mathematical structure and still leave difficult calculations. It can also specify several physically or mathematically possible situations consistent with observations. These are different dimensions. We therefore include later task selections and native parameter values in the work domain even when the underlying source is completely known. A singleton evidence set does not by itself settle which computations a useful depiction should expose.

The accepted work must identify its native referents and commitment. Examples of such commitments are a specified selected individual, every member of a selected set, an unknown actual member, an admissible mathematical witness, or an exact joint feasibility question. These are descriptions of what the person needs to find out. They do not specify a diagram, a correspondence between pictures, or an algorithm for following a feature.

### Proposition 1 — Undeclared meaning cannot be recovered from identical input

Suppose the same supplied native material and purpose wording admit intended meanings `m₀` and `m₁`. Suppose some native case requires different accepted answers under those meanings. A procedure receiving only that shared input cannot guarantee one correct unqualified answer for both meanings.

**Proof.** The input to the procedure is identical in the two cases, so a deterministic procedure has the same result. That result cannot equal two distinct required answers. Randomization supplies no guarantee: every possible random outcome still has the same conditional distribution on the two identical inputs, and an outcome cannot be correct for both different required answers. ∎

This is not a reason to invent a default. The sound responses are to keep the meanings tagged with their native consequences, or ask a question whose answer changes between the meanings. An observation about the subject and a clarification of intended work are different information sources. A physical measurement cannot decide a person's intended comparison merely because it distinguishes two mathematically definable quantities.

If every remaining intended meaning warrants the same accepted decision in every admitted situation and future use, no further choice is necessary for that decision. Agreement on familiar calibration examples alone does not prove such agreement.

### Direct finite admission

The automatically checked route requires all of the following to be explicitly finite:

1. Native record, referent, selection, report and returned-witness domains. Different accounts may have disjoint sorts and independent names.
2. Every unknown native factual role that can affect the work, with a finite bound on its argument positions. Such a role may say which native assignments are compatible, which calibration is admissible, or which event occurrences can relate specified native referents. It is not a chosen graphical interpretation.
3. Native laws and supplied observations as finite tables or structurally total bounded expressions over those domains.
4. Native changes, their possible reports, failure/availability semantics, and the finite record of original selections or history facts that the accepted work can later inspect.
5. The native correctness condition for accepted answers and witnesses, as a finite table or a structurally total bounded predicate. Arbitrary finite predicates are allowed. The implementation's convenient formula grammar does not determine this work after construction.

The user need not supply the answers. A bounded native correctness predicate `P(x,c,a,w)` can say whether native answer `a`, with witness `w`, satisfies requested context `c` in complete native situation `x`. The constructor evaluates this predicate over its finite original domains to derive the answer relation. It does not replace the original job by whichever query syntax happens to be implemented. This evaluation and any mathematical proof identifying the native predicate are charged; the latter cannot be hidden as a free translation.

An explicitly listed native finite state/event table is already a precise native mathematical subject. A supplied arbitrary program that claims to enumerate a finite state space is not automatically equivalent to such a table. Nor is a person's assertion that a monitor remembers enough an automatically checked proof. The admission verifier checks finite syntax, supports, field consistency and total tables. If a nonfinite or computationally implicit source is reduced to this format, a separate proof must establish that reduction's exactness for the original work.

An arbitrary host-language predicate is permitted as an integration convenience in `finite_core.py`, but is explicitly marked outside automatic totality admission. The `FiniteConstraint` expression language instead admits only finite Boolean combinations of typed membership and cardinality predicates. It terminates by structural recursion on the given finite expression. A checked bounded native program can be evaluated at every tuple to obtain the same finite table; its evaluation cost belongs to construction.

The source of a bound matters. A bound on live physical referents supplied by the subject is admissible. A bound on remembered history chosen merely because a renderer has six fields is not. If the job asks about an unbounded origin record, unbounded count, or posterior quantity, a finite hidden-state carrier alone does not prove admission. Either retain that information outside a finite-state claim, restrict the accepted job, or prove a finite sufficient native description.

## 3. The finite native interpretation universe

Let the original native type domains be finite sets `D₁,…,Dₖ`. For each unknown factual role `Rⱼ`, let its original argument support be

\[
P_j=D_{j,1}\times\cdots\times D_{j,r_j}.
\]

The role's interpretation is an arbitrary subset of `Pⱼ` until the native source or work imposes further conditions. Arity zero is allowed: its one possible argument tuple is `()`, so its two interpretations are false and true. A role with an empty positive-arity support has just the empty interpretation.

The maximal unpruned interpretation universe is

\[
\mathcal U=\prod_j\mathcal P(P_j).
\tag{1}
\]

A role that relates two accounts is not assumed functional, total, injective, symmetric, operation-preserving, or a bijection. A continuation role is not assumed to equate endpoint descriptions. Such conditions are added only when required by the native subject or the accepted job. Each proposed restriction must have its own native justification.

Let `C(u)` be the conjunction of the original native laws, grounding records and accepted semantic restrictions. It is evaluated jointly on a complete assignment `u∈𝒰`. The admissible interpretations are

\[
\Omega=\{u\in\mathcal U:C(u)\}.
\tag{2}
\]

An interpretation assigns every role simultaneously. A relation chosen once by the native source remains the same assignment in every query and event that reuses it. The construction does not resample a compatible correspondence separately for each finding.

### Theorem 2 — Exhaustive finite grounding

For a directly admitted original brief, enumeration of (1) followed by its original finite constraint check returns exactly all interpretations permitted by that brief.

**Proof.** Every role interpretation on its stated support is a subset of that support and therefore appears exactly once in its power-set enumeration. The finite product enumerates every simultaneous assignment exactly once. Every native interpretation satisfies the original constraint and is retained. Conversely every retained assignment assigns all roles on their original supports and satisfies all stated native constraints, so it is an admissible interpretation of this finite brief. No diagram, proposed alignment or continuation rule enters this argument. ∎

This is a model-enumeration theorem for the original finite specification, not an assertion that every unconstrained relation expresses the same intended meaning. When intended meanings differ, the candidate record retains their meaning tags. When the brief fails to give a truth condition or bound for a task-relevant role, Theorem 2 has no admitted input for that role. The procedure must clarify or report that specific admission failure.

### Safe pruning

Suppose the original constraint entails a shape property `Hⱼ(Rⱼ)`. Replacing the power-set enumeration for that role by an exact enumeration of relations satisfying `Hⱼ` preserves (2).

**Proof.** Every native-valid assignment already satisfies `Hⱼ`, so none is removed. A shaped assignment is still accepted only after the same full native constraint check, so none is added. ∎

For example, exact enumeration of bijections can use permutations if the native job establishes that each element on either side has exactly one partner. Mere convenience does not establish that premise. The core's `warrant` field records the reason supplied by the caller; the presence of a string is not a proof of it. Controls compare each optimized enumerator with an independent filter of the full relation power set.

## 4. Why auxiliary descriptions need not be preselected

A useful mathematical description may introduce scalar pairs, a solution set, a class of experiments, a possible calibration, a family of paths, or an explanatory witness. The source need not have named those kinds. What matters for coverage is their full contribution to the accepted native work.

### Definition — Finite task interface

The task interface consists of the bounded native input contexts, returned native values and witnesses, and the finite transition/observation information that the original job can inspect. It includes every identity, multiplicity, count, original selection and history fact that can alter an accepted answer. An auxiliary description may have richer internal notation, but a use of that description must ultimately produce values or incidences in this interface.

### Lemma 3 — Task-interface extensionalization

Suppose the original brief has an admitted finite task interface. Every auxiliary interpretation allowed by the original brief has a complete finite table of its task-interface contributions. Two auxiliary descriptions with the same full table are interchangeable for every admitted current reading; if their transition and observation contributions also agree, they are interchangeable for every admitted future path.

**Proof.** There are finitely many native input contexts and finitely many allowed returned values, witnesses and event/report facts. For each context record the complete jointly valid output relation, including the native witness that relates its fields. The union of these finitely many rows is a finite table. Equal tables answer every current admitted context equally. When successor-interface tables also agree, induction on the length of a native action/report path proves equal joint results after every finite path. ∎

The method therefore need not enumerate names or definitions of every imaginable auxiliary mathematical kind. Interface-role supports can be formed directly from the native context, answer and witness domains: an answer role has argument tuples `(c,a,w)`, and an event role has native old-state, action, report and new-state positions. The source's correctness predicate supplies the native constraints on those tables. No preferred intermediary concept or graphical dictionary is needed to form these generic incidence positions. The canonical full table is itself a derived mathematical description that meets the job.

The construction enumerates all such finite interface tables and checks their native constraints. A proposed concept that contributes a previously missing task distinction must change one of those tables. A concept with exactly the same contributions can supply an explanation or a shorter calculation, but it cannot establish an additional native answer within this contract. The theorem does not claim that every arbitrary table is realized by a proposed unbounded auxiliary ontology; a table is admitted exactly as a finite model of the original specified constraints. An additional ontology that changes those constraints is a change to the original mathematical brief and needs its own admission argument.

The lemma does **not** permit discarding auxiliary identity or multiplicity whenever two records have equal incidence to the initially displayed atoms. For example, one auxiliary record `u` incident to native atom `a`, and two distinct records `u,v` both incident to `a`, induce the same set of incident native atoms. They differ if the job counts or selects the records. The count or selection domain must then be part of the task interface. `verify_finite_core.py` preserves this counterexample.

Similarly, a finite current interface does not establish finite future memory. A later question about an original individual may distinguish states with identical current marks. A path statistic that is unbounded under the accepted job cannot be silently truncated. If arbitrary mathematical definitions are permitted to introduce unbounded new observable referents or undecidable answer conditions, the finite interface assumption fails; it is not repaired by invoking this lemma.

This is the upstream coverage step. The admissible finite supports and native truth conditions come from the original material and accepted work. The discovered descriptions are the task-interface distinctions, complete witness relations and their derived residual classes. They are not supplied as a dictionary between already finished pictures.

## 5. Exact joint readings and actual evidence

Let `X` be the finite native scenario state space after complete interpretations, retained selections and required native memory have been included. A state may have fields for independently presented accounts, an admissible relation between them, current native values and original selections. Their product is a single native scenario, not a product of independently chosen displayed outputs.

Let `B⊆X` be the states compatible with the evidence actually supplied. For findings `f₁,…,fₙ`, define the exact joint answer relation

\[
J_B=\{(x,f_1(x),\ldots,f_n(x)):x\in B\}.
\tag{3}
\]

The state reference in each row is the common native witness. A finding that itself returns a set or relation must retain that entire set or relation as its value, or enlarge the native scenario by its explicitly shared assignment before taking projections. Flattening several possible mathematical witnesses into independent output columns loses information.

### Theorem 4 — Joint reading and evidence descent

For nonempty `B`, the complete tuple `(f₁,…,fₙ)` is recoverable as an actual answer from the available evidence exactly when its value is constant on `B`. Otherwise the set of tuples projected from (3) is the exact qualified answer. Empty `B` means inconsistent evidence.

**Proof.** If the tuple is constant, that value is correct for every state compatible with the evidence. If two states in `B` give different tuples, a rule receiving the same evidence must return the same value for both and therefore cannot be correct for both. The tuples in (3) are precisely those with a compatible native witness. No actual state exists when `B` is empty, so constancy on that empty set establishes no actual answer. ∎

An empty mathematical search is different: it says that no requested mathematical witness exists. The native subject can remain consistent. A selected possible witness is also different from a reliable observation that the unknown actual case was that witness.

Two separately accurate readings combine by intersecting their common native-scenario references and retaining the joint findings for each surviving reference. Their source identity must bind the same scenario-key interpretation, not merely the same filename. At different times, an explicit original-scenario or trace witness, or the native path relation, must establish the connection; matching current-state names does not establish continuation. They do not combine by taking a Cartesian product of independently possible values. In a universe with rows `(0,0),(0,1),(1,0)`, both coordinate projections permit `0` and `1`, but `(1,1)` has no native witness. That counterexample is executed by the core controls.

Likewise a known split into simultaneous destinations `{a,b}` and uncertainty between the single destinations `{a}` and `{b}` are distinct answers. Origin counts, distinct-current-state counts and multiplicities are distinct functions and must receive distinct field names when the work observes them.

### When one view already determines another contribution

Let a first view have exact decoder `v:X→Y`, and let `q:X→A` be the contribution promised by another view. On an admissible domain `B`, the second contribution is determined by the first exactly when

\[
v(x)=v(x')\Longrightarrow q(x)=q(x')
\quad(x,x'\in B).
\tag{4}
\]

Equivalently, there is a function `d:v(B)→A` with `q=d∘v` on `B`. The implication defines `d` independently of the chosen representative, and the factorization proves the implication. For continued use, replace `q` by the complete future-answer behavior in §8. The second depiction may still reduce a particular calculation or explain a theorem; informational redundancy alone does not decide that separate benefit.

## 6. Comparisons of independently presented accounts

Keep native identities on the two sides distinct until their source or accepted comparison supplies a warrant. A repeated name is a string equality, not a native identification. An exact algebraic isomorphism establishes the laws it preserves; it need not establish that independently calibrated report magnitudes denote the same quantity.

The original comparison work identifies what predictions or witnesses are wanted on each applicable side. The complete candidate interpretation specifies the corresponding native readout relation. For a candidate `u`, a later comparison request `c` has a joint native answer

\[
K_u(c)\subseteq A_c\times B_c\times W_c,
\tag{5}
\]

where `W_c` records the native witness or calibration linking the two findings. The finite candidate enumeration permits arbitrary relations until native facts justify a narrower shape. It does not maximize the number of operations identified and then declare that result to be the purpose.

A proposed alignment is inadequate for the accepted work if it merges two admitted native cases with different required values of (5), or if it licenses a transferred prediction without a witness satisfying the native comparison condition. Because both the cases and comparison contexts are finite in the admitted remit, exhaustive evaluation either supplies the separating native case or verifies agreement on every accepted context. A separating case produces a new native prediction or witness on each applicable side, not just an internal success score for the proposed map.

The supplied Q196 diagnostic demonstrates the distinction outside any chosen finite example. The nonnegative simplex `u+v+w=1` is in bijection with the nonnegative spherical patch `a²+b²+c²=1` through `(u,v,w)=(a²,b²,c²)`. This correspondence preserves the full contribution budget and aligns pure landmarks. It does not identify independently calibrated raw reports `u` and `a`. The triple `(a,b,c)=(2/3,2/3,1/3)` is native-valid on the spherical side because `4/9+4/9+1/9=1`, whereas `u=v=2/3` is impossible on the simplex because their sum exceeds one. Squared contributions at that spherical point give the valid simplex triple `(4/9,4/9,1/9)`. Both conclusions follow exactly from the displayed native equations. The first correspondence is valid for contributions; the second comparison exposes a raw-magnitude difference. Neither semantic choice follows from the pure landmarks alone. This is the supplied control, not a fresh discovery claim.

If two admissible interpretations disagree on a requested prediction, an attainable native observation may distinguish them. If every attainable report leaves an answer-disagreeing alternative, the observation planner certifies that obstruction. If the choice is one of intended meaning rather than subject evidence, ask the native purpose question or retain meaning-tagged outcomes. If all interpretations agree on the accepted decision, the decision can proceed without selecting one interpretation.

Swapping the account presentations transposes the corresponding joint relation and swaps their native question domains. It does not reverse a one-way implication or erase an asymmetric measurement access assumption. Presentation invariance means transporting all these native facts, including asymmetries, together.

## 7. Native changes, selected individuals and recorded paths

Represent a native action by a finite relation with reports:

\[
T_a\subseteq X\times O\times X.
\tag{6}
\]

An edge `(x,r,x')` means that the native action can move complete scenario `x` to complete scenario `x'` while reporting `r`. A missing transition has its stated native availability meaning. Failure or silence that can occur must be represented by its native report; it is not silently treated as identity or as evidence eliminating an inconvenient possibility.

Selected-origin information and fixed latent choices are part of `X` whenever they can affect later accepted answers. For an action/report record `(a,r)`, the exact evidence update is

\[
F_{a,r}(B)=\{x':\exists x\in B, (x,r,x')\in T_a\}.
\tag{7}
\]

### Theorem 5 — Exact continuation through every fresh finite path

Starting with exactly the admitted initial scenarios, repeated application of (7) returns exactly the states reachable along native histories compatible with the recorded action/report path. Complete trace witnesses can be retained when the work asks about those histories themselves.

**Proof.** At path length zero the statement is the initial evidence condition. The next native record extends a compatible history precisely along an edge with its action and report. Equation (7) includes every such successor and no other successor. This proves the statement by induction. If distinct histories end at the same stored state but can differ in a later accepted answer, the proposed state description violates the original admission requirement; retain the missing native monitor or full trace before applying the finite-state theorem. ∎

Let `E(h)` denote a path's endpoint description and `c(h)` the continuation of a selected referent under the accepted meaning of continuation. Endpoint descriptions suffice exactly when `c` is constant on each admitted fiber of `E`. Two paths with identical endpoint descriptions and different `c` are a complete counterexample. A shortest or visually plausible path chosen after the fact supplies a possible witness, not the actual performed path.

The continuation may be a single native value, a simultaneous set of descendants, a partial map from original individuals, a lost-value marker, or alternatives across complete native scenarios. These return types follow from the job's native meaning. The construction does not infer physical identity from equal current coordinates or behavior.

### Presentation isomorphism

Suppose native states, actions and reports are renamed by bijections `ρ,α,β`, and all laws are transformed so that

\[
(x,r,x')\in T_a
\iff
(\rho x,\beta r,\rho x')\in T'_{\alpha a}.
\tag{8}
\]

Then

\[
\rho(F_{a,r}(B))=F'_{\alpha a,\beta r}(\rho(B)).
\tag{9}
\]

**Proof.** Membership on either side means that some `x∈B` has the corresponding native edge. Equation (8) and bijectivity make these conditions identical. Induction gives the same statement for every finite path and its complete trace witnesses. Renaming the native outputs by their declared bijections transports the joint answer relations as well. ∎

An isomorphism between endpoints alone is not a record that a mere presentation change occurred. The same permutation can describe a physical exchange or a relabeling. Their native event semantics, original selections and transformed observations must decide which claim is warranted.

## 8. Complete future coverage and minimum necessary distinctions

The finite evidence machine has states `B⊆X`, native action/report symbols, update (7), and the complete accepted current joint answer as output. Internal interpretation-record keys, timestamps and execution counters are not added to the compared output unless the accepted work observes them. Their references may still be retained internally to warrant combinations. Native answer relations are compared as relations, independently of an arbitrary row enumeration order. Include whether a record sequence is feasible; the empty evidence set is distinguished. Include all permitted later native selections, observations and task-mode changes as native interface actions, with a finite native work monitor when required.

For evidence states `B,C`, define

\[
B\equiv C
\iff
\text{every admitted finite future action/report path gives equal required
joint answers and equal feasibility from }B\text{ and }C.
\tag{10}
\]

Start with equality of current output and repeatedly refine by current output and all successor block labels. There are at most `2^{|X|}` evidence states, so this process terminates on the reachable states.

### Theorem 6 — Residual sufficiency, minimality and separating suffixes

The fixed-point partition is exactly (10). Its quotient is a complete deterministic online reader for every accepted later selection and finite path. Every deterministic exact reader must distinguish inequivalent evidence states. A pair of inequivalent states has a finite separating suffix, which the refinement or a pair-state search can return.

**Proof.** After `j` refinement stages, equivalent states agree on every output after every suffix of length at most `j`; induction proves this from the successor rule. At a fixed point, equivalence is preserved by every action/report successor. Induction on arbitrary future length proves agreement on every finite suffix. Conversely, complete future agreement implies agreement at every finite stage. If an exact deterministic reader assigned the same combined display-and-memory state to two inequivalent evidence states, their separating suffix would force it to return one output where the native task requires two different outputs. ∎

This is the residual theorem already established in Q198, applied after the complete native-grounding construction. The present result does not claim that minimization invents a missing referent, calibrated quantity or identity meaning.

If the quotient has `r` reachable states, any fixed-width binary encoding of the combined deterministic reader state needs at least `ceil(log₂ r)` bits, and assigning a distinct code to each class attains that bound. This is an information-state bound. It is not a bound on diagram area, number of text labels, learned conventions, arithmetic work, or human reading time.

One view may already expose the whole quotient and every native joint answer row. Additional views are mathematically optional factorizations. A second view contributes no additional promised answer exactly when its contribution factors through the first view's decoder; for continued use use (10). There is no presentation-independent minimum number of sheets or panels: one may combine two depictions on one sheet or split one display into two without changing its native reading power. A claimed optimum in layout or cognitive work needs an independently specified cost or usability criterion.

## 9. Attainable clarifications and exact negative results

Let `g:X→A` be the original fact to be learned. For a nonempty evidence state, learning it means that `g` becomes constant on the compatible native states. An observation action may change the physical subject, but to count as learning this original fact its state description must retain `g` and its native transition must preserve that retained value. Otherwise an action that forces a new answer could be misreported as discovering the old one.

An available observation is legal in every still-compatible native state and has at least one possible native report/successor in each. On the reachable nonempty evidence states, let

\[
W_0=\{B:|g[B]|=1\},
\]

and iterate

\[
W_{n+1}=W_n\cup
\{B:\exists a\text{ available throughout }B,
\ \forall r\text{ feasible},\ F_{a,r}(B)\in W_n\}.
\tag{11}
\]

### Theorem 7 — Guaranteed observation policy or obstruction

For the finite admitted native observation protocol, the least fixed point of (11) is exactly the set of evidence states with a guaranteed finitely terminating policy that determines the original fact. The first rank is the minimum worst-case number of unit-cost observations. Outside the fixed point, every available observation has a feasible successor that remains outside it; these native branches certify that no guaranteed finite policy exists under the stated protocol.

**Proof.** A depth-zero policy succeeds exactly on `W₀`. A policy of depth at most `n+1` takes an observation available in every compatible native state and succeeds within depth `n` after every feasible report, exactly the recursive clause. Conversely each rank supplies such a policy, decreasing rank on every branch. If a finite-branching policy guarantees termination on every native branch, it has finite depth: otherwise choose recursively a child with arbitrarily long remaining branches to obtain an infinite branch, contradicting the guarantee. Thus every guaranteed policy enters a finite stage. At a nonwinning fixed-point state, an observation with only winning successors would add that state, so an adverse nonwinning successor exists for every available observation. ∎

This is the Q198 observation fixed point, with the original-fact preservation obligation made explicit. Repeated observations that might remain inconclusive forever do not give a guarantee without an additional fairness or probabilistic assumption. An experiment available only in some compatible states is not guaranteed unless its failure behavior is itself a specified attainable report.

A negative result therefore returns concrete incompatible native answer witnesses and either the relevant native distinction that must be observed or a closed nonwinning-set certificate. Restricting the promised work to a coarser answer constant on the existing possibilities is another exact repair. Adding a mathematical idea can also justify a smaller complete state description, but that sufficiency requires its own proof.

## 10. Constructing a complete diagram and legitimate readings

The construction can always produce one finite incidence/transition depiction for an admitted finite brief:

1. Marks name the derived residual decision states, with inspectable exact native-scenario references.
2. Each state has the complete native joint answer relation for every accepted current context; one row retains one common native scenario and all its findings.
3. Each directed event/report edge denotes the exact quotient transition induced by (7), with its native edge witnesses available for inspection.
4. Meanings not selected by the accepted work are separately tagged. Alternative actual scenarios and simultaneous members of a returned set have different row/panel syntax.
5. Native predictions on both independently presented sides retain their own labels and the explicit comparison witness or implication.
6. A continuation refers to the retained original selection and actual recorded path. A possible path is labelled possible; a presentation change carries the native isomorphism warrant.

The geometric decoder reads labels and incidence, not color resemblance or an unrecorded matching heuristic. A designer may factor the complete relation into more explanatory diagrams after establishing their exact decoders and common-witness relations. The proof of coverage does not depend on anticipating which exact instance or path a later reader selects.

The finite construction is an existence and correctness result, not a claim that every finite result is small or comfortable to inspect. The powerset and relation search costs can be exponential. An implementation budget must report incomplete if exhausted. It cannot report an impossible native distinction or a complete design from an unfinished search. All preparation, native translation, labels, retained interpretations, paths, bindings and returned witnesses must be counted when comparing with native overviews.

A rich native overview may already expose every required fact and enable the same direct native calculations. Accurate views joined by the strongest justified native identities or relations can also suffice. The complete construction permits choosing either baseline. It supplies a proof of what distinctions are necessary for the job; it does not establish a universal speed advantage from adding derived pictures.

## 11. The combined upstream completeness theorem

### Theorem 8 — Complete discovery throughout the admitted original-input remit

Take any original finite grounded operational brief admitted by §2, or any original source with a separately verified exact reduction to such a brief. Suppose its accepted work has the finite task interface of §4, including every task-relevant identity, multiplicity and history fact. Then there is a terminating effective procedure that:

- enumerates every interpretation permitted by the original native supports and constraints before choosing a preferred comparison or persistence rule;
- finds every task-consequential distinction between candidate interpretations, or verifies that they agree on all accepted future work;
- derives complete joint answer relations and their native witnesses, including questions combining current evidence, cross-account comparison and native change;
- constructs a sound and sufficient incidence/transition reader for every later accepted selection and every finite native path;
- determines exactly when one view's promised contribution is determined by another;
- returns a guaranteed resolving observation policy when one exists, and an explicit obstruction with incompatible native possibilities otherwise;
- is equivariant under native presentation isomorphisms preserving all relevant facts.

**Proof.** Theorem 2 gives every native interpretation; Lemma 3 shows why no admitted auxiliary description contributes an omitted interface distinction. The finite constraint check removes exactly the native-invalid interpretations. Form the finite product of interpretation, native current state, original selection and admitted finite work monitor. Equation (3) and Theorem 4 preserve every current joint answer and common witness. Theorem 5 preserves exactly the possible native histories after every finite path. The product construction uses the same native scenario for comparisons, evidence and updates, so their combinations remain exact; it does not rely on separate marginal correctness. Theorem 6 yields the finite sufficient reader and every future separating suffix. Equation (4) decides redundancy by finite comparison on the admitted domain. Theorem 7 decides guaranteed attainable resolution. Equation (9) proves presentation equivariance of all these constructions. Every stage enumerates finite supports or reaches a monotone fixed point in a finite lattice, so it terminates mathematically. ∎

The theorem's interpretation coverage follows from exhaustive bounded native model construction and task-interface extensionalization, rather than from a premise that a designer has already selected the correct useful views. Its exact limitation is equally explicit: the original brief must determine the relevant finite semantics. A missing purpose meaning cannot be supplied by quantifying over a convenient diagram library. A claimed finite abstraction cannot be admitted merely because the subsequent implementation succeeds on examples.

For a continuous or unbounded native source, proving an exact reduction is a substantive additional task. For instance, if the original work observes a finite set of settings and a path invariant modulo an explicitly proved finite equivalence, that invariant may provide the needed finite monitor. The reduction must prove both that every native possibility maps to an admitted finite scenario and that every finite scenario used as a possibility has a native witness, together with exact outputs and updates. An approximation or one-way simulation establishes only its stated one-sided conclusions, not the full theorem.

## 12. Implementation and verification

`finite_core.py` implements the subject-independent finite part. It has no built-in source domain, account alignment, feature vocabulary or persistence choice. Its constraint grammar is a structurally total evaluator of native incidence facts, not the grammar of all questions a user is allowed to ask. An arbitrary bounded native correctness predicate may be converted to a finite table before it is used. Its optional arbitrary Python callback remains explicitly outside automatic totality admission.

The implementation preserves exact native scenario witnesses in joint rows; distinguishes inconsistent actual evidence from an empty possible-witness search; rejects a join between different native source identities or commitments; keeps fixed native parameters through the supplied transition tables; and requires observations to preserve the original target fact. Shape pruning, budget limits and native source identity each have explicit qualifications.

`verify_finite_core.py` checks the core with independent finite expected results:

| Verification | Complete executed range |
|---|---|
| Typed relation enumeration | Seven relation shapes on every pair of domain sizes zero through three: 112 cases, compared with the full power-set filter. |
| Joint native grounding | All 64 assignments to a binary and unary role; exactly ten satisfy the independently stated finite constraint. |
| Residual quotient | All 5,898 binary-output deterministic machines with one through three states and two symbols; 52,746 ordered state pairs compared with independently enumerated short-word profiles. |
| Separating suffixes | 23,608 returned separators checked for disagreement and shortest length. |
| Observation policies | 3,784 comparisons with independently enumerated adaptive decision trees for all one-through-three-state two-channel static observation systems and binary targets. |
| Native path equivariance | 124 path/presentation comparisons, plus endpoint-alias and fixed-latent-choice counterexamples. |
| Negative semantic controls | Marginal joint ghosts, auxiliary multiplicity loss, actual/possible confusion, vacuous evidence, type collapse, unsupported shape restriction, budget exhaustion, unavailable observations and target-changing interventions. |

These tests establish the stated implementation results, not the universally quantified theorem by enumeration of examples. `finite-core-verification.json` binds the exact code and checker hashes.

## 13. Why unrestricted effective coverage is impossible

The finite source syntax of a mathematical problem does not imply a finite decidable job. Here is a direct obstruction requiring no conjecture about human creativity.

### Theorem 9 — No total effective universally sufficient diagram constructor

There is no effective procedure that, for every finitely specified exact mathematical subject and finitely specified native question, terminates with a finite diagram and an effective reading procedure guaranteed to return the exact answer to that question.

**Proof.** Suppose such a procedure exists. Given a deterministic program `P` and input `x`, specify the exact native subject to be its standard step-by-step computation. The native question is whether this computation ever halts. This subject and question have finite descriptions and a determinate answer. Run the assumed constructor and its promised effective reader. Their guaranteed termination decides whether `P(x)` halts.

To see that no such halting decider `H` exists, define a program `D(y)` that loops forever when `H(y,y)` says “halts,” and halts immediately when it says “does not halt.” Apply `D` to its own program description. If `H(D,D)` says it halts, the definition makes it loop. If it says it does not halt, the definition makes it halt. Both cases contradict the correctness of `H`. Therefore the assumed universally successful constructor and reader cannot exist. ∎

Calling both answers possible would not satisfy this input: the program and input already specify one exact computation, and the accepted job asks its determinate behavior. A diagram of all observed finite prefixes is a valid weaker deliverable but does not establish the promised full answer.

The same obstruction prevents automatic certification that an arbitrary supplied program is a total native-law checker or that an arbitrary claimed state abstraction is sufficient for every future question. The admission test must check a finite table, bounded syntax or an independently verified certificate; it cannot solve those semantic properties for all programs.

### Exact repairs

| Obstruction | What restores a warranted result |
|---|---|
| Two intended meanings fit the supplied wording and require different answers. | A native purpose clarification separating those meanings, or separately tagged consequences. If all accepted decisions agree, no meaning choice is needed for those decisions. |
| Several actual native situations fit the evidence and give different requested answers. | A target-preserving native observation policy whose reports separate the answer classes, or the exact alternatives with a no-policy certificate. |
| The endpoint description erases path or selected-origin information. | The relevant performed record, an attainable native observation, or a proved sufficient path/origin invariant. If none is available, keep the incompatible continuations. |
| An auxiliary construction observes identities, counts or history beyond the proposed finite interface. | Extend the native interface with justified finite bounds, prove a sufficient reduction, or restrict the accepted work. |
| An arbitrary computation's eventual behavior is requested. | Restrict to a finite time horizon, supply a finite-state reachability/cycle model, or supply a sound problem-specific proof. No uniform guaranteed effective repair for every program is possible. |
| A correct finite construction exceeds a resource budget. | A separately proved better construction or a narrower accepted work promise; an unfinished search remains explicitly incomplete. |

These boundaries close the general design claim at the level justified by the input. The result is a complete theorem throughout the original finite operational remit, together with proofs that the unrestricted automatic goal is false and that missing native meaning or evidence cannot be repaired by additional pictures alone.
