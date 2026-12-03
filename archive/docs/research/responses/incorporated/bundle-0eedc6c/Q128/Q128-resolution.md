# Q128 · Discovering mathematical kinds, depictions, and witnessed translations

## 1. Resolution and constructive scope

There is a uniform constructive solution **relative to a declared construction language, source-level experiments, and reader costs**. The method derives candidate kinds and correspondences from the source, checks their meanings, and selects whole collections by the cost of correct interactions. It retains incomparable collections and rejects an asserted translation when a source witness disproves it.

The source laws alone do not determine which distinctions a reader should pay to retain. Nor can several views strictly outperform an unrestricted single summary: that summary can store the same data and run the same interface. These are obstructions with proofs below, rather than unspecified future work.

The positive guarantees are:

1. **Unbounded finite scope.** For every explicit finite relational model, every finite construction bound, and every finite reader contract, the construction terminates and returns exactly the nondominated correct collections in that comparison class. There is no fixed bound on the size of the input model.
2. **All finite histories for finite actions.** A finite action-closure certificate proves the interpretation of every command word, regardless of length. The proof is by induction on words, not extrapolation from a bounded sample.
3. **Executable discovery without target-kind parameters.** The accompanying program takes only states and command tables. It derives transformation values, observation profiles, their functional or many-valued translations, inverse-image sets, kernel partitions, and joint execution incidences. A separate verification path checks completeness for this particular grammar.
4. **A complete comparison criterion.** Construction, storage, lookup, navigation, retained selections, updates, and reading all have explicit prices. Exact answer tables, the original source, and the best admitted single summary are competitors.

The general finite grammar and its exhaustive optimization are specified and proved here. The supplied program implements the smaller action grammar in §9; it does not claim to implement arbitrary finite-type synthesis. The numerical reader experiment uses its own explicit finite menu. These scopes are kept separate throughout.

## 2. Source language and the choices that remain external

### 2.1 An effective source language

A source is a finite many-sorted relational structure

\[
M=(S_1,\ldots,S_k;R_1,\ldots,R_m),
\]

with explicitly finite sort domains. A domain can be enumerated directly or supplied by a finite constructor such as the bounded-list construction below. A relation or operation graph is supplied either as tuples or by a total bounded evaluator over those domains. The evaluator language permits typed finite loops and acyclic definitions, not unbounded general recursion. Its graph is therefore effectively enumerable; its declared functionality and, if applicable, totality are checked. Equality in a source sort is identity of its declared member identifier. Equality of labels printed on a screen is not a replacement for this identity.

An interpreted finite relation is distinct from a physically materialized lookup table. For example, a word’s last command is computable by the source interpreter without an existing last-command index. Constructing that index incurs the construction costs used in §11. Explicit-table models are the special case in which the relation tuples are already supplied.

Source experiments are typed finite relational expressions: equality, native relation tests, conjunction, disjunction, negation, finite quantification, tuple formation, and iteration bounded by an explicitly supplied finite domain. They can request values, sets of satisfying assignments, or further selections. Every experiment terminates by finite enumeration.

The source may specify a finite list universe by an integer bound \(L\):

\[
H_L=\coprod_{j=0}^{L}A^j.
\]

Its equality is exact sequence equality. Concatenation is partial when the result exceeds \(L\). The operations `last` and `pop` are partial at the empty sequence. Treating undefinedness as a separate result makes them total observations if needed. The source may instantiate every declared member; a source query can inspect any native tuple or operation value. A finite database may restrict the allowed query inputs, but its interpreted universe must also admit the prefixes and bounded concatenations required by the declared experiments. Exact virtual slices can supply prefixes without copying their symbols; their denotation still has sequence equality.

For a finite action table \(\delta:A\times X\to X\), execution is the source expression

\[
\operatorname{run}(\epsilon,x)=x,\qquad
\operatorname{run}(wa,x)=\delta(a,\operatorname{run}(w,x)).
\tag{1}
\]

Words execute from left to right. Section 7 extends the derived action semantics to \(H=A^*\). Only that extension, and the stated structural theorems, assert results for all word lengths. Exhaustive verification of a particular \(H_L\) does not establish a theorem about arbitrary histories.

### 2.2 Permitted task information

A designer may supply a source-level question such as

\[
\operatorname{run}(h,1),\quad
\operatorname{run}(hk,x),\quad
(\operatorname{last}(h),\operatorname{pop}(h)),
\]

or

\[
\text{find }(k,z)\text{ such that }
\forall x\;[\operatorname{run}(h,x)=y
\iff\operatorname{run}(k,x)=z].
\tag{2}
\]

Equation (2) mentions only histories, states, execution, and equality. It does not name an effect sort, an inverse-image sort, or a map between them.

The other external choices are a construction budget, permitted reader actions and layouts, source-retention policy, source-edit scenarios, and prices or workload frequencies. If frequencies are absent, the method returns a Pareto frontier instead of inventing a preferred workload. If questions are absent, one possible declared default is all source experiments up to a syntax bound, again with separate cost coordinates.

The method chooses derived sorts, equivalences, witnesses, maps or relations, depictions, indexes, materializations, navigation programs, and which of these belong in a selected collection. Source members or desired intermediate maps are not hidden in a list of task parameters.

## 3. A generic language that generates kinds and correspondences

### 3.1 Finite constructions

Fix the following grammar once, before receiving the subject. A type expression may form:

| Construction | Members | Equality |
|---|---|---|
| Source sort \(S\) | Declared source identifiers | Identifier identity |
| Product \(D\times E\) | Pairs \((d,e)\) | Coordinate equality |
| Tagged sum \(D+E\) | A tag and a member of its indicated type | Equal tag and equal indicated member |
| Powerset \(\mathcal P(D)\) | Subsets of \(D\) | Equal membership for every \(d\in D\) |
| Defined subset \(\{d:D\mid\phi(d)\}\) | Satisfying members | Equality inherited from \(D\) |
| Quotient \(D/{\sim}\) | Equivalence classes | \([d]=[e]\iff d\sim e\) |

Relations are typed formulas over source relations, equality, membership, and previously constructed finite types. Quotient construction is admitted only after reflexivity, symmetry, and transitivity have been checked. Quantification ranges over explicit finite types.

Function graphs are particular subsets of \(D\times E\); the checker tests functionality. Finite relations and functions can themselves become members of powerset types. A fixed least-fixed-point macro is allowed for positive operators on a finite powerset; repeated application from the empty set terminates. Equivalently, it can be implemented by bounded finite iteration.

These constructors already express the following reusable operations:

\[
\begin{aligned}
\operatorname{Image}(f)&=\{f(d):d\in D\},\\
\operatorname{Ker}(f)&=\{(d,e):f(d)=f(e)\},\\
\operatorname{Fiber}(R,e)&=\{d:R(d,e)\},\\
\operatorname{Tab}(g,d)&=\{(e,g(d,e)):e\in E\}.
\end{aligned}
\tag{3}
\]

The same macros apply to every eligible relation or operation. None depends on recognizing words such as “swap,” “counter,” or “undo.” A source with no useful instance of a macro incurs no obligation to display its result.

Bounding the total syntax length, number of declarations, and reader-program length makes the candidate set finite. All identifiers in a declaration refer to earlier declarations or the finite input. Finite literal labels are charged by their encoded length. Thus there is no unbounded collection of zero-cost constants at a fixed bound.

### 3.2 What a certificate records

For each candidate kind, a certificate gives its defining expression, enumerated members, equality test, and construction provenance. A quotient certificate gives the complete equivalence relation or its equivalent class assignment.

For each candidate correspondence it gives:

- typed endpoints and a complete relation;
- an expression interpreting that relation in the source;
- witness variables and their binding to retained source variables;
- totality, functionality, injectivity, and surjectivity claims that apply;
- counterexamples to failed functional translations;
- an explicit account of which distinctions the forward relation removes;
- the indexes and reader instructions needed to follow it.

“Forgets” has an exact meaning for a function \(f\): the source distinctions removed are the unequal pairs in \(\operatorname{Ker}(f)\). For a relation, the output is a set of possible targets; there need not be a single kernel or a single chosen inverse.

**Proposition 1 — exact functional descent.** Let \(q:D\twoheadrightarrow Q\) and \(f:D\to E\). A function \(\bar f:Q\to E\) with \(f=\bar f q\) exists exactly when

\[
q(d)=q(d')\Longrightarrow f(d)=f(d').
\tag{4}
\]

If it exists it is unique. If it does not, a pair \(d,d'\) violating (4) independently disproves the proposed translation.

*Proof.* Necessity follows by applying \(\bar f\) to the equal values. For sufficiency, define \(\bar f(q(d))=f(d)\); (4) proves independence of the chosen description, and surjectivity gives uniqueness. The finite checker tests every pair. □

For a nonfunctional result the method keeps

\[
R(q(d),f(d))
\]

with all compatible source witnesses. It does not choose one target arbitrarily.

A further distinction matters. For a relation \(P\subseteq D\times E\), existential projection to quotient classes always defines a relation. But answering the original relation from those classes requires saturation:

\[
P=(q_D\times q_E)^{-1}((q_D\times q_E)(P)).
\tag{5}
\]

The checker labels an existential “possibly related” translation separately from an exact factorization satisfying (5).

### 3.3 Uniform finite correctness and completeness

**Theorem 2.** For every finite source \(M\) and finite syntax bound \(b\), all well-typed constructions in the grammar can be enumerated, evaluated, and checked. The resulting list is complete relative to that grammar and bound.

*Proof.* Enumerate finite strings of length at most \(b\) over the fixed syntax and finite input identifiers. Type checking and dependency checking are finite. Every admitted constructor produces a finite set from already evaluated finite sets. Every formula is evaluated by finite quantification. Equivalence, functionality, and other advertised conditions are finite universal tests. An induction on declaration order proves the interpretation of every accepted declaration. An induction on expression syntax proves that every well-typed expression within the bound occurs in the enumeration. □

This is an effectiveness theorem, not a polynomial-time theorem. Repeated powerset construction can make the search impractical. A faster restricted grammar has a smaller completeness claim, as the executable demonstration explicitly does.

## 4. Depictions and mathematical identity

The renderer language is also fixed in advance. Its elementary forms are named atoms, ordered fields, tuple rows, finite-set member lists, incidence matrices, function arrows, and command ribbons. It can permute a layout, split a relation into linked panels, or show a selected member with its incident witnesses. These are candidate depictions generated from type and relation structure; the designer does not supply a picture for every kind.

A depiction has a declared decoder or a declared observational scope. If it claims to identify a complete member of \(D\), its decoder must return that member. Two depictions of the same \(d\in D\), such as a function table and an arrow diagram, are alternate presentations of **one member**. A command word and its induced function are **different members of different types**, connected by execution semantics. A function and its inverse-image subset are also different members, linked by an incidence relation.

Equal visible marks need not identify retained selections. For example, two selected source histories may both display the identity permutation while their exact history identifiers remain different. The interface must either show a disambiguating history label, retain that distinction in a priced selection record, or explicitly offer to discard it. It may not infer source equality from identical pixels.

For a quotient, a displayed shortest source word is a checked witness of the quotient value. It is not the actual history and not a claim of an invariant choice of a preferred description.

The examples below use these generic depictions:

| Member being depicted | Generated depiction |
|---|---|
| Exact word \(aab\) | Command ribbon `a · a · b` |
| Function \((2,1,3)\) on positions \(1,2,3\) | Table `1↦2, 2↦1, 3↦3`, or the same three arrows |
| One-position observation | Its named final position |
| Subset \(\{1,2\}\) | Marked source-state list with exactly 1 and 2 selected |
| Partition \(\{\{0\},\{1,2\}\}\) | Set-of-sets table; blocks are identified by their memberships |
| Witnessed relation | Incidence table with a selectable row and its retained source assignments |

Rendering variants compete under the same cost criterion as the underlying kinds. A semantically redundant extra picture may still be worthwhile when it reduces reading cost; its construction and navigation costs are charged.

## 5. Selection is a relation of source assignments

A selection is not merely a set of highlighted quotient labels. Maintain a relation \(\Sigma\) of satisfying assignments to the source and derived variables introduced during the session. In particular, the original variables the task promises to retain remain bound.

For a correspondence with witness formula \(W_e(z,a,b)\), let \(V\) be the old typed variable set and \(V'\) its extension by the new variables. Following the correspondence and then selecting a target condition \(\psi(b)\) gives the natural join

\[
\Sigma'=\{\sigma':V'\to\text{the declared types}:
\sigma'|_V\in\Sigma,\ W_e(z,a,b)[\sigma'],\ \psi(b)[\sigma']\}.
\tag{6}
\]

Variables declared to denote the same source history or execution use the same variable identifier. Other witness variables are freshly named. A relation between two independently chosen histories introduces two history variables. This prevents accidental identification as well as accidental loss of correlation.

The original witnesses still possible are exactly the projection of \(\Sigma'\) to the retained original variables. A display can show a smaller projection, but this does not change the session relation. Forgetting a source variable is a separate, visible operation with an explicit cost and loss of information.

**Theorem 3 — exact transport through any finite sequence.** Repeated use of (6) returns exactly the source assignments satisfying the initial selection and every traversed witness formula and target selection.

*Proof.* At step zero this is the definition of the initial relation. A step extends an assignment precisely when the next witness formula and selection hold. Thus it adds one conjunction with the stated variable bindings. Induction gives exactly the conjunction for the entire sequence. Projection to the original variables is exactly existential quantification over the newly introduced variables. □

Replacing \(\Sigma\) by separate unary projections can create assignments that satisfy each projection but not their conjunction. The counter example in §9 gives explicit false results from that replacement. Selection storage, joins, and any indexes that accelerate these joins are part of the cost model.

## 6. Selecting whole collections

### 6.1 Reader contracts and complete charges

A collection \(C\) specifies a dependency graph of constructed values and indexes, retained source data, visible depictions, witnessed correspondences, and interaction policies. A source-level scenario specifies initial data, user selections and questions, permitted updates, and the exact required answers and remaining-source-witness sets.

The device has finitely described actions: locate a panel or record, inspect a field, evaluate a native relation, traverse an indexed correspondence, scan an unindexed relation, retain or update a selection, render a result, and edit source data. Assign each action a nonnegative rational tariff. Charge storage and syntax length separately. An exact-source pointer is permitted only if the pointed-to data remain available, and their retention is charged; a pointer cannot replace missing data.

For each collection record

\[
v(C)=(K(C),B(C),S(C),R_1(C),\ldots,R_t(C),U_1(C),\ldots,U_r(C)),
\tag{7}
\]

where \(K\) is synthesis cost when comparing complete pipelines, \(B\) is construction, \(S\) is storage, \(R_j\) is the entire reader scenario cost, and \(U_j\) is an update scenario cost. A scenario cost includes locating, following correspondences, retaining selections, and reading; these are not charged only at the final answer.

The construction cost is the cost of the **union of required dependency declarations**, with each actually reused result built once. Correspondences can be materialized or computed on demand, but their construction and access costs cannot both disappear. Update scenarios include repairing invalidated indexes and retaining or reporting the loss of selected source witnesses.

For a fixed bound, finite source and finite interaction horizon, the complete reader state space is finite. Enumerate all bounded policies, execute them on all admitted source assignments and branches, and reject policies with a wrong answer or wrong remaining-witness set. Dynamic programming is an alternative only on observation histories or belief states, with the same information restrictions; allowing an action chooser to inspect hidden source values would change the contract. Every surviving policy has a computable cost vector. All source-dependent constants and answer tables embedded in its code incur their construction and storage charges.

One policy must work on every admitted input, using only observations it has actually obtained. Selecting a different cheapest path with foreknowledge of each correct answer is not a reader policy. When requests retain state or reuse code, enumerate the whole policy and request sequences rather than independently minimizing incompatible per-request implementations.

The search itself is not free. If a single exhaustive run supplies every candidate, its measured search cost is common to subsequent choices made from that run. Against a baseline that never performs that search, it must be added to the synthesized pipeline. A deployment comparison that omits search is explicitly conditional on the compiled alternatives already being available.

### 6.2 Selection theorem

Define \(C\preceq D\) when \(C\) and \(D\) satisfy the same source-level contract and every coordinate in (7) for \(C\) is at most the corresponding coordinate for \(D\). Say \(C\) dominates \(D\) if at least one inequality is strict.

**Theorem 4 — complete bounded selection.** Enumerating the constructions, depictions, materializations and interaction policies within the declared bounds, checking their semantics, and removing dominated candidates returns exactly the Pareto-optimal feasible collections in that comparison class. Every excluded candidate has either a semantic counterexample or a dominating feasible candidate.

*Proof.* The candidate enumeration is finite and complete by Theorem 2 and the finite reader-state construction. Exact simulation decides correctness and every tariff. Comparing all feasible pairs is therefore decisive. A returned candidate has no dominator; an excluded correct candidate has an enumerated dominator; and no unenumerated in-class dominator exists. □

A checker can verify soundness of one selected collection from its semantic and cost certificates. To verify **optimality**, it must also check the complete candidate enumeration or a valid lower-bound proof. Checking only feasibility is not an optimality certificate.

Given nonnegative workload weights, minimize their scalar product with (7); retain ties. A dominated candidate can never improve such an objective. A Pareto frontier can have members that no weighted sum uniquely selects, so the complete frontier must not be replaced by weighted-sum solutions alone.

This criterion selects collections rather than individually ranking quotients. A pair of views can reuse a construction, save a sequence of correspondence traversals, or preserve an otherwise lost joint selection. Conversely, a smaller quotient with expensive inverse navigation can lose to a larger one. None of those effects is determined by the number of quotient classes.

All three required baselines are included:

| Baseline | Admitted behavior and charged costs |
|---|---|
| Draw only the source | Read and compute from the original records; charge all scans, interaction, and results |
| Store direct answers | Materialize the admitted source questions; charge construction, keys, answer cells, access, and repairs |
| Best single summary | Enumerate every admitted one-summary implementation and its reader policies, including lossless summaries if permitted |

It is valid for the result to recommend a baseline. The method is not required to reward an extra view merely because it can be generated.

### 6.3 A sharp limitation of the single-summary comparison

**Proposition 5 — packaging obstruction.** If the single-summary class may store any tagged record and run the same reader programs, every finite collection has a single-summary implementation with the same data and operations, up to the stated dispatch cost.

*Proof.* Store the collection's declarations, indexes, depictions, and selection state as fields of one record. Replace each reference into the collection by a reference to the corresponding field. Execute exactly the original reader operations. If field addressing is already part of the device, there is no additional cost. Otherwise add the fixed field-dispatch charge. □

Consequently, strict multi-view superiority requires a real restriction, such as one fixed static display, bounded display area, or forbidden indexed access to hidden fields. Counting a product as “one” while allowing its same navigation cannot establish superiority of “many.” The numerical comparison in §11 explicitly retains this packaging tie.

## 7. The adjacent-swap separating case

Let \(X=\{1,2,3\}\), and supply only

\[
a=(2,1,3),\qquad b=(1,3,2),
\tag{8}
\]

plus exact command words and the source experiments in §2. A named token's initial placement is a bijection from token names to positions; apply the derived position function to its initial position. Equality on every initial position is therefore equality of effects on every starting arrangement of named tokens.

The fixed finite-function construction forms \(X^X\), starts at the identity function, and closes under appending source commands. The result is the six permutations of \(X\). For a word \(h\), write

\[
T_h(x)=\operatorname{run}(h,x).
\]

This notation is an explanatory name for a discovered action table, not a supplied target type.

**Proposition 6 — all-history interpretation.** The generated finite set \(F\) is exactly \(\{T_h:h\in A^*\}\), and

\[
T_{hk}=T_k\circ T_h.
\tag{9}
\]

*Proof.* Every generated table has a stored source word: the identity has \(\epsilon\), and an appended generator extends the word. Conversely, induction on a word uses the checked closure under each generator to show its table belongs to \(F\). Equation (9) follows by induction on \(k\) from (1). This finite generator certificate covers all finite words. □

For every nonempty \(I\subseteq X\), the method also constructs

\[
O_I=\{(f(i))_{i\in I}:f\in F\}.
\]

Two descriptions denote the same member exactly when their indicated coordinate values agree. Translations between profiles are inferred by Proposition 1. No list of requested profiles or projection maps is supplied.

### 7.1 Exact distinctions and refusals

| Source histories | Equal effect? | Same observation from position 1? | Same actual undo? |
|---|---:|---:|---:|
| \(\epsilon,aa\) | Yes, both identity | Yes | No: only \(aa\) has a last command; its prefix is \(a\) |
| \(\epsilon,b\) | No | Yes, both end at 1 | No |

For the second pair, starting at position 2 gives final positions 2 and 3. Thus \(O_{\{1\}}\to O_{\{2\}}\) is not a function. Selecting final position 1 from initial position 1 leaves two effect values, identity and \(b\). Following the effect relation and then the position-2 relation yields the alternatives 2 and 3, with their distinct source witnesses.

The one-position reading is also insufficient for composition of arbitrary histories. Prepend \(a\) to \(\epsilon\) and \(b\): histories \(a\) and \(ab\) send position 1 to 2 and 3. Thus the one-position equivalence is not a left congruence on words. It is stable under appending the same continuation, because equal current positions evolve equally, but this is weaker than supporting arbitrary composition of two effect values.

More generally, let \(O=\{T_u(x_0):u\in A^*\}\) be the reachable orbit of a selected initial state. Then

\[
\forall u,v\;\operatorname{run}(uhv,x_0)=\operatorname{run}(ukv,x_0)
\iff T_h|_O=T_k|_O.
\tag{9a}
\]

For the forward implication, choose the empty suffix and a prefix reaching each \(x\in O\). For the reverse implication, each prefix reaches such an \(x\), and applying the same suffix preserves equality. Thus closing a one-token experiment under the permitted prefix and suffix contexts derives exactly the action distinctions on its reachable orbit. In the adjacent-swap source the orbit is every position, so this construction derives full effect equality. The stronger reading is forced by the extra source-level experiments, not by a preferred visual vocabulary.

The history-to-effect map forgets exact command identity, length and order whenever different words induce the same function. The effect-to-profile map forgets values at unobserved coordinates, except where the source law makes them recoverable. The inverse of either map is initially a relation.

Inverting the permutation is not undoing the actual last command. The effect of \(aa\) and its inverse are both identity, whereas removing its last command leaves effect \(a\).

### 7.2 Two translations with an exact retained history

Select the actual history \(aa\), follow \(H\to F\) to the identity effect, and then follow \(F\to O_{\{1\}}\) to final position 1. Throughout, the retained original-history set is \(\{aa\}\). Returning to the history view still permits the actual undo operation.

If the first selection is deliberately replaced by only “effect is identity,” its possible histories include \(\epsilon\), \(aa\), \(bb\), and further words. Their different undo results must remain alternatives. No renderer or inverse arrow may reconstruct \(aa\) from that effect value alone.

### 7.3 Arbitrary actual undo cannot use a finite history quotient

**Proposition 7.** A summary that supports the full repeated actual-undo transcript, including the empty-history test and each removed command, must distinguish every pair of different words.

*Proof.* The transcript lists the word in reverse order and ends at the empty history. Equal transcripts imply equal words. Hence a summary determining the transcript is injective on histories. For a nonempty command alphabet there are infinitely many histories, so no finite summary domain suffices. With two commands and a length bound \(L\), there are \(2^{L+1}-1\) histories, requiring at least \(\lceil\log_2(2^{L+1}-1)\rceil\) bits for a fixed-length exact code. □

The last bound concerns the retained history value, not a requirement to materialize every possible history. A stored word of length \(L\), or a persistent sequence with its retained nodes charged, supplies the necessary information.

## 8. Related members witnessed by several source data

The following generic construction goes beyond a chain of one-history quotient labels. From the evaluation relation

\[
E(f,x,y)\iff f(x)=y
\]

form the nonempty subsets

\[
\mathcal B=\{\{x:f(x)=y\}: f\in F,\ y\in\operatorname{im} f\}.
\tag{10}
\]

Equality in \(\mathcal B\) is subset equality. Its incidence is

\[
I(B,f,y)\iff\forall x\;[x\in B\iff f(x)=y].
\tag{11}
\]

This is a relation with three typed arguments. Although \((f,y)\mapsto B\) is functional on realized outputs, \(B\mapsto f\), \(B\mapsto y\), and \(f\mapsto B\) need not be functional. The method emits those directions as relations unless a finite check proves more.

To certify a member of \(\mathcal B\), the checker examines all relevant execution entries, including negative membership tests. A source run witnessing \(x\in B\) is different from the certificate proving the exact equality in (11). An empty inverse image has only exclusion tests and no actual execution witnesses. The demonstration deliberately restricts selectable observation fibers to nonempty sets; unrealized \((f,y)\) pairs are explicitly marked absent.

Another generated type is

\[
\mathcal K=\{\{f^{-1}(\{y\}):y\in\operatorname{im}f\}:f\in F\}.
\]

Its members are partitions of source states, equal when their block memberships agree. A partition here is the family of equivalence classes of the relation \(\operatorname{Ker}(f)\) defined in (3); the family of blocks and the relation of ordered pairs are canonically interconvertible but are different typed values. The map \(F\to\mathcal K\) forgets output labels and retains which initial states become indistinguishable under that function. Kernel-to-block incidence is a relation to \(\mathcal B\). The criterion may discard kernel views if no charged interaction benefits from them.

## 9. Fresh subject with target kinds and maps withheld

### 9.1 Input and independent checks

The new input is exactly:

```json
{
  "states": ["0", "1", "2"],
  "commands": [
    {"name": "u", "table": [1, 2, 2]},
    {"name": "d", "table": [0, 0, 1]}
  ]
}
```

There is no `effects`, `fibers`, `kernels`, `projections`, or diagram field. The parser rejects additional fields. The same program receives the adjacent-swap and cyclic inputs.

The fixed executable grammar performs finite function closure, every nonempty coordinate observation, every induced correspondence between these profiles, the construction (10), and kernels. These are generic method choices. They are not inferred from a promise that a particular target type should appear.

The verifier independently enumerates all \(n^n\) functions, computes the reachable subset by word length, enumerates possible observation vectors and set partitions, and checks every advertised value and correspondence. It does not call the discovery procedures. Its explicit execution limit is \(n\le4\); the generator itself has no fixed state-count limit. This verification establishes complete output for the declared action grammar, not for every expression of §3.

### 9.2 Derived effects and member depictions

The following rows are all discovered effects. Row names are shortest source-word witnesses; they do not identify an actual selected history. Columns are also a complete generated depiction of each function.

| Witness word | \(f(0)\) | \(f(1)\) | \(f(2)\) | Append \(u\) | Append \(d\) |
|---|---:|---:|---:|---|---|
| \(\epsilon\) | 0 | 1 | 2 | \(u\) | \(d\) |
| \(u\) | 1 | 2 | 2 | \(uu\) | \(ud\) |
| \(d\) | 0 | 0 | 1 | \(du\) | \(dd\) |
| \(uu\) | 2 | 2 | 2 | \(uu\) | \(uud\) |
| \(ud\) | 0 | 1 | 1 | \(u\) | \(dd\) |
| \(du\) | 1 | 1 | 2 | \(uu\) | \(d\) |
| \(dd\) | 0 | 0 | 0 | \(uud\) | \(dd\) |
| \(uud\) | 1 | 1 | 1 | \(uu\) | \(dd\) |

This is saturation at the ends of a three-level counter. The interpretation follows from the supplied tables; that human description is not used by the program.

The four kernel members are

\[
\{\{0\},\{1\},\{2\}\},\quad
\{\{0\},\{1,2\}\},\quad
\{\{0,1\},\{2\}\},\quad
\{\{0,1,2\}\}.
\]

The seven nonempty coordinate subsets generate seven profiles. Among the 49 ordered profile pairs, 19 define functions and 30 require many-valued relations. Identity correspondences are included in those counts.

### 9.3 A member with several source witnesses

The six distinct nonempty inverse fibers and all their effect/output witnesses are:

| Subset member \(B\) | All pairs \((f,y)\) satisfying (11) | Original run witnesses for \(|h|\le3\) |
|---|---|---:|
| \(\{0\}\) | \((\epsilon,0),(u,1),(ud,0)\) | 4 |
| \(\{1\}\) | \((\epsilon,1)\) | 1 |
| \(\{2\}\) | \((\epsilon,2),(d,1),(du,2)\) | 4 |
| \(\{0,1\}\) | \((d,0),(du,1)\) | 6 |
| \(\{1,2\}\) | \((u,2),(ud,1)\) | 6 |
| \(\{0,1,2\}\) | \((uu,2),(dd,0),(uud,1)\) | 24 |

In particular,

\[
u^{-1}(\{2\})=(ud)^{-1}(\{1\})=\{1,2\}.
\]

This identifies two subset descriptions while keeping their unequal effect/output witnesses distinct. Certifying the first description uses \(u(1)=u(2)=2\) and \(u(0)=1\). One positive run does not certify the whole subset.

There are 14 nonempty effect/output incidences and 24 effect/input/output execution rows. The 15 exact histories through length three give 45 original execution rows; effect equality does not identify their exact history fields.

### 9.4 A two-correspondence probe with the complete original witnesses

Select \(B=\{1,2\}\). With exact histories of length at most three, the possible original execution records are

\[
\begin{split}
\Sigma_B=\{& (u,1,2),(u,2,2),\\
&(udu,1,2),(udu,2,2),\\
&(ud,1,1),(ud,2,1)\}.
\end{split}
\tag{12}
\]

A record is an exact word, its initial level, and its final level.

1. Follow the inverse-fiber/effect incidence. Its possible effect values are \(u\) and \(ud\).
2. Select effect \(u=(1,2,2)\). The first four records in (12) survive.
3. Follow the effect/final-level incidence **using those retained records**. Only final level 2 remains possible.

The exact histories still possible are \(u\) and \(udu\); the initial levels still possible are 1 and 2. Selecting final level 1 must return the empty witness relation.

If the subset restriction is discarded, the complete function \(u=(1,2,2)\) has possible outputs 1 and 2. Output 1 would introduce initial level 0, which (12) excluded. Thus the test distinguishes witness-preserving transport from composing marginal incidence relations.

## 10. Changing the question or the law

### 10.1 Different source questions

For the question \(\operatorname{run}(h,0)\), the eight effects have only three distinguishable answers:

\[
\begin{array}{c|l}
0&\epsilon,d,ud,dd\\
1&u,du,uud\\
2&uu.
\end{array}
\]

An observation profile for coordinate 0 is sufficient for this question. It is insufficient for arbitrary starting levels: \(\epsilon\) and \(d\) agree at 0 but disagree at 1. Prepending \(u\) also separates their coordinate-0 answers. Changing the task to composition for arbitrary initial levels therefore changes which single profile is admissible without further source access.

Actual undo demands still more. Histories \(uud\) and \(ddu\) induce the same constant function \((1,1,1)\), but removing their last commands leaves \(uu\) and \(dd\), with effects \((2,2,2)\) and \((0,0,0)\). Even the post-undo **effect** does not descend from the current effect in this source. A retained original word or sufficient history data is necessary.

The cost calculation in §11 makes the corresponding recommendation change explicit: composition-only selects an effect cache; undo-only selects a history-prefix cache; a mixed workload selects both, with a packed single-record tie.

### 10.2 Changed law, unchanged discovery grammar

Change only the command tables to

\[
u=(1,2,0),\qquad d=(2,0,1).
\tag{13}
\]

The same procedure now discovers three cyclic effects, one kernel partition, and three nonempty inverse fibers, all singletons.

| Verified quantity | Saturating law | Cyclic law |
|---|---:|---:|
| Effects | 8 | 3 |
| Coordinate profiles | 7 | 7 |
| Functional ordered profile correspondences, including identities | 19 | 49 |
| Many-valued ordered profile correspondences | 30 | 0 |
| Nonempty inverse fibers | 6 | 3 |
| Kernel partitions | 4 | 1 |
| Effect/input/output execution rows | 24 | 9 |

Observation from initial level 0 now determines the complete effect: identity, \(u\), and \(d\) send it to 0, 1, and 2 respectively. The formerly invalid reverse translation from that observation to the effect becomes a checked function. Every realized pair \((f,y)\) also determines a unique initial level.

Actual histories still do not become equal. For example, \(\epsilon\) and \(ud\) have equal effects, but only the latter has a last logged command. A change in the action law can add functional translations without supplying actual-history information.

## 11. A complete charged comparison with construction reuse

This experiment uses the three-position swap source. Its purpose is to demonstrate selection of a collection by complete interaction costs, including a case where selecting its members independently gives the wrong answer. It is an explicit discrete device, not a measurement of human reading speed.

### 11.1 Data, questions, and device

There are ten independently supplied forward command streams with lengths

\[
11,13,15,17,19,21,23,25,27,29.
\]

Their total length is 200 and their mean length is 20. Their actual commands are not given to the reader for free. The original 200 stream cells remain stored under every plan. Costs below are additional to this common retained source storage.

The source questions are:

\[
F(h,k,p)=\operatorname{run}(hk,p),\quad h\ne k,
\]

and

\[
U(h)=(\operatorname{last}(h),\operatorname{pop}(h)).
\]

Composition inputs are uniformly distributed over the 90 ordered pairs of distinct stream identifiers and the three initial positions. Undo inputs are uniform over the ten streams. A composition query therefore scans 40 commands on average when answered from the source. Each reader program must nevertheless be correct for every admitted query input and every possible assignment of command letters to the streams. Each request begins with its visible input identifiers and fresh scratch registers; the persistent information across requests is exactly the chosen paid cache or caches. An uncharged cache of previous answers is not part of the source-only plan.

The permitted prefix output is an exact virtual-word reference \((h,j)\), denoting the first \(j\) commands of retained stream \(h\). For undo, \(j=|h|-1\). This does not copy the prefix. Equality of such word values is equality of their yielded command sequences, not reference identity. If a task demands printing the prefix, its \(j\) symbol reads must be added. Here the task explicitly requests selecting the exact prefix for further work.

The device prices each of the following at one unit:

- locating one indexed entry or stream;
- retaining one input identifier or initial-position value as a persistent user-selection binding;
- advancing one stream command while updating its fixed-size native-state register and stream metadata;
- loading or writing one cache cell;
- applying one stored three-position transformation to a position;
- reading one answer field;
- updating the selected word to its exact prefix reference.

A fixed three-position row and a command/position index fit in a cell of the declared device. Thus one effect value fits in one cell. The scan register may maintain the native token row, the last command and the current cut count simultaneously. For source composition it instead tracks the selected token position, so no additional row-to-position projection is hidden in the final read. Ordinary loop indices and temporary register contents are not persistent user selections. Source streams are independently stored: a builder locates each stream once before its forward scan. It also pays to locate existing cache entries it reads. A new output table is written sequentially at its current writer position, paying for each cell write. Source streams permit forward scanning, not unpriced seeking to their last cell. If a different device prices these operations differently, the calculation must change.

The finite implementation menu admits: source-only reading; an effect cache \(E\); a last-command/cut cache \(U\); both caches built in one pass; a raw complete direct-answer table; and packed single-record versions of these caches. No other implementation is claimed to be optimized by this numerical example.

### 11.2 Exact construction and interaction prices

An effect cache uses ten source lookups, one pass through the 200 source cells and ten writes: build cost 220, storage ten cells. The undo cache uses the same ten lookups and one pass with twenty writes: build 230, storage twenty cells. Constructing both in the same pass costs \(10+200+30=240\), rather than \(220+230\).

The reader routes have the following prices:

| Route | Complete decomposition | Cost |
|---|---|---:|
| Source composition | Locate two streams 2; retain \(h,k,p\) 3; scan 40; read answer 1 | 46 |
| Effect-cache composition | Locate two entries 2; retain \(h,k,p\) 3; follow/load two effects 2; apply twice 2; read 1 | 10 |
| Source undo | Locate 1; retain \(h\) 1; scan 20; read last/cut 2; update selected prefix 1 | 25 |
| Cached undo | Locate 1; retain \(h\) 1; read last/cut 2; update selected prefix 1 | 5 |
| Direct-table composition | Locate \((h,k,p)\) entry 1; retain \(h,k,p\) 3; read 1 | 5 |

For cached undo, reading the two fields is the correspondence traversal; counting separate loads and the same field reads would count the same device action twice. Retained identifiers are charged even when the final displayed answer is a single position.

For five composition queries and five undo queries, construction plus expected reader cost is:

| Implementation | Build | Additional final stored cells | Expected per \(F\) | Expected per \(U\) | Expected total |
|---|---:|---:|---:|---:|---:|
| Source only | 0 | 0 | 46 | 25 | **355** |
| Effect cache only | 220 | 10 | 10 | 25 | **395** |
| Undo cache only | 230 | 20 | 46 | 5 | **485** |
| Both caches, one construction pass | 240 | 30 | 10 | 5 | **315** |
| Packed single summary with both caches | 240 | 30 | 10 | 5 | **315** |
| Raw direct answers, any admitted builder | At least 490 | 290 | 5 | 5 | **At least 540** |

Storage is the additional final resident-cell count and is a separate Pareto coordinate in this calculation; there is no additional per-cell rental fee. Introducing such a fee adds it explicitly rather than silently changing the totals. Peak construction storage is a different resource: the concrete raw-table builder below can retain ten temporary effect cells in addition to its 290 final cells. No claim that 290 bounds its construction peak is made.

Each cache alone is more expensive than source-only reading at this workload. Together they are cheaper because their construction reuses the source pass and their query savings apply to different source questions. This is a reason for their joint selection that cannot be obtained by sorting quotient cardinalities or independently accepting individually profitable views.

### 11.3 The direct-answer lower bound permits optimized construction

The raw table has \(3\cdot10\cdot9=270\) composition answer cells and twenty undo fields: 290 stored cells. The table must be uncompressed and fully materialized to belong to this baseline class.

Every correct builder in the stated streaming model must inspect all 200 source command cells. If it leaves a cell unread, replace that command by the other adjacent swap. Cancellation of the invertible prefix and suffix transformations shows that the history's effect changes. Composing with any different history preserves this inequality, and some starting position distinguishes the results. The builder would produce the same table for two inputs requiring different answers. Thus it is incorrect on one of them.

Writing the 290 materialized cells is also charged, so every builder costs at least \(200+290=490\), even ignoring its additional locator costs and allowing intermediate effect values to construct answers efficiently. Adding the ten query costs gives the lower bound 540 above.

A concrete optimized builder first makes temporary effect and undo caches for 240 units. For each of the 90 ordered history pairs it locates two entries, loads two effects, applies them at the three positions using six applications, and writes three outputs: thirteen units per pair. Its build cost is \(240+90\cdot13=1410\), and its expected mixed-workload total is 1460. This is a checked upper bound, not a claim that 1410 is the minimum table-construction cost. The lower bound already proves the comparison against 315.

If answers may be compressed or generated on demand, those implementations belong in the broader summary comparison. Calling the effect factorization a compressed answer table gives the same implementation and must receive the same price.

### 11.4 Changed recommendations, search costs, and updates

The exact finite-menu enumeration produces:

| Source workload | Selected cache implementation | Build plus expected interaction cost | Expected source-only cost |
|---|---|---:|---:|
| Ten composition queries, no undo | Effect cache | 320 | 460 |
| Twenty undo queries, no composition | Undo cache | 330 | 500 |
| Five of each | Both, or their packed single-summary version | 315 | 355 |

With construction, storage, composition latency and undo latency as separate coordinates, source, effect-only, undo-only, both, and the concrete raw-answer plan are pairwise nondominated; packed copies tie their unpacked counterparts. A scalar workload can select one while the Pareto calculation retains the others.

These totals are deployment costs. If newly synthesizing the chosen implementation adds \(K\) units compared with directly using the source, the expected mixed-workload total is \(315+K\). It beats the source exactly when \(K<40\), ties at 40, and loses when \(K>40\). The complete criterion in §6 uses this charge. There is no assertion that exhaustive general synthesis will cost less than 40 units or that its runtime is hidden in the number 315.

The numerical menu assumes immutable streams. To admit source changes, extend its contract and recompute its costs. For example, replacing a length-\(\ell\) stream invalidates its effect and undo values. Under this device, rebuilding both costs \(1+\ell+3\) units for locating, scanning and writing, plus the priced invalidation and selection checks. The raw composition table has \(6(m-1)\) answer cells *potentially* affected by a changed history among \(m\) histories; they are the two directed pairs with every other history, at three starting positions. This is the set requiring validation, not a claim that all their values necessarily change. Retained prefix references need an immutable version identifier or explicit reselection if the underlying stream is replaced. That extra version retention is charged.

For the inverse-fiber question (2), the same criterion can compare scanning a function's values on demand with materializing its fiber incidences. It includes the cost of constructing exact subsets, locating the incidence, and retaining the relation (12). The discovery of a fiber does not itself force it into every selected interface.

The executable `cost_check.py` checks the menu totals, all 280 composition/undo contexts on its supplied streams, the 200 unread-cell counterfactuals used to illustrate the lower bound, the workload changes, and the packing tie. The general unread-cell argument above supplies the all-input lower bound.

## 12. A structural theorem beyond the finite gallery

For every \(n\ge1\), take levels \(X_n=\{0,\ldots,n-1\}\) and commands

\[
u(x)=\min(x+1,n-1),\qquad d(x)=\max(x-1,0).
\]

**Theorem 8.** Every nonconstant generated effect has a unique form

\[
f_{a,p,r}(x)=a+\min(\max(x-p,0),r-1),
\quad 2\le r\le n,\quad 0\le a,p\le n-r.
\tag{14}
\]

All \(n\) constant functions also occur. Hence

\[
|F_n|=n+\sum_{k=1}^{n-1}k^2
=n+\frac{n(n-1)(2n-1)}6.
\tag{15}
\]

For \(n\ge2\), the distinct nonempty inverse fibers are exactly the \(n\) singletons, the \(n-2\) proper nonsingleton initial segments, the \(n-2\) proper nonsingleton final segments, and \(X_n\). Thus there are \(3n-3\) such subsets.

*Proof.* The identity has \((a,p,r)=(0,0,n)\) when \(n\ge2\). Append \(u\) to (14). If \(a+r<n\), increase \(a\) by one. Otherwise the top level is clipped: increase \(a\), decrease \(r\), and leave \(p\) unchanged. When \(r\) becomes one the result is constant. Append \(d\). If \(a>0\), decrease \(a\). Otherwise increase \(p\) and decrease \(r\), again obtaining a constant if only one image level remains. The bounds in (14) are preserved. Constants remain constants. This proves closure.

Conversely, (14) is realized by the left-to-right source word

\[
d^p u^{n-r}d^{n-r}u^a.
\tag{16}
\]

After the first command block the level is \(\max(x-p,0)\). The next two blocks replace it by \(\min(\max(x-p,0),r-1)\). The final block adds \(a\) without further clipping. Each constant \(c\) is realized by \(d^{n-1}u^c\). Thus all listed functions occur.

For a nonconstant function, its minimum value gives \(a\), its image cardinality gives \(r\), and the largest initial level mapped to \(a\) gives \(p\). These recover the parameters uniquely. For fixed \(r\) there are \((n-r+1)^2\) choices, giving (15).

The bottom inverse fiber of a nonconstant function is an initial segment, the top inverse fiber is a final segment, and any intervening inverse fiber is a singleton. Constants give \(X_n\). Every listed segment and singleton is realized by some parameters in (14); therefore the list is exact. For \(n=1\), there is one effect and one nonempty fiber. □

The accompanying independent checker verifies equality of the generated and normal-form sets, every realization word, and the exact fiber sets for \(n=1,\ldots,8\). The proof above establishes the result for every \(n\).

This transfers beyond a finite gallery: the reusable effect catalog has cubic cardinality in the number of levels, and the reusable inverse-fiber catalog has linear cardinality, independently of history length. In contrast, two-command histories through length \(L\) have \(2^{L+1}-1\) members. This is a structural reuse result. It does not imply that materializing either catalog is always cheaper than reading the supplied history; the reader criterion decides that separately.

## 13. Symmetry and genuine underdetermination

Let \(g\) be an automorphism of the source, including any permutation of native symbols that the signature permits. It acts on products, subsets, relations, and quotients by transporting their members. The interpreted constructors commute with this transport. If the admitted construction/rendering language, its bounds, the questions, device and tariffs are invariant too, collections \(C\) and \(gC\) have equal semantic adequacy and equal cost vectors. An encoding that assigns different literal lengths to exchanged identifiers can violate this cost-invariance hypothesis; it must not be treated as an invariant semantic preference.

**Proposition 9 — equivariant choice obstruction.** If an automorphism fixes the entire source/task input but exchanges two distinct equally admissible choices, an equivariant deterministic selector cannot select exactly one of those choices.

*Proof.* If the selector returned \(C\), equivariance would require its output on the unchanged input also to be \(gC\ne C\). This is a contradiction. □

The correct output is the orbit of tied choices, an invariant collection, or a choice explicitly justified by additional data. A distinguished named token in the question, an asymmetric access cost, or a declared display order can justify a choice. Lexicographically sorting input identifiers is a reproducibility convention, not a theorem that the first layout is intrinsically better. If the signature declares each name as a rigid constant, permutations moving those constants are not automorphisms of that signature.

The minimum additional information depends on the ambiguity:

| Ambiguity | Sufficient additional information |
|---|---|
| Which of incomparable correct collections to prefer | A workload, tariff, hard resource constraint, or declared choice among the remaining cost vectors |
| Which history produced an effect | An actual source-history identifier with retained data, or equivalent distinguishing history information |
| Which target of a many-valued correspondence to select | A source witness or a further source-level predicate that makes the target unique |
| Which symmetry-related orientation to display | A symmetry-breaking anchor or an explicitly conventional order |
| Which glyphs a reader finds easier | A declared reader model or measured costs; the laws do not determine these costs |

There is no universal numerical “one extra bit” answer. If a value has \(k\) possible retained source witnesses and exact resumption requires selecting one, a fixed-length code requires at least \(\lceil\log_2 k\rceil\) additional bits. A symmetric choice requires data whose stabilizer fixes the intended choice. Both requirements depend on the actual ambiguity.

### 13.1 Why the arbitrary-computable-source extension is impossible

The finite source language is a substantive scope restriction. Suppose source operation descriptions could be arbitrary programs, even total programs on the natural numbers, and the method always decided whether their complete effects were equal. Given a machine \(e\), define the total function

\[
f_e(t)=\begin{cases}1&\text{if }e\text{ halts within }t\text{ steps},\\0&\text{otherwise.}\end{cases}
\]

Then \(f_e\) equals the zero function exactly when \(e\) never halts. A terminating complete equality procedure would decide halting. The standard undecidability result rules this out; the reduction here shows its precise relevance to derived-kind equality. See Turing [5].

One may extend the method with a decidable semantic fragment or checked proofs. In a general proof-enumeration extension, sound accepted translations are possible, but termination and completeness for every semantic truth are not promised. This is an obstruction, not an unimplemented finite-case step.

## 14. Relation to the four supplied engines

The following observations are based on the pinned implementation files, not their titles alone.

| Pinned engine | Existing mechanism | Requirement added by this resolution |
|---|---|---|
| `discovered_readings` [1] | Enumerates finite operation congruences and elementary action readings | Heterogeneous derived finite types, complete witnessed relations, and whole-collection reader costs |
| `auxiliary_objects` [2] | Generates incidence supports and chooses covers under explicit record/field objectives | A general interpretation grammar plus navigation, retained selections, construction and update charges |
| `coherent_views` [3] | Derives transported marks after context graphs, overlaps and overlap maps are supplied | Derivation of the types and correspondences themselves; explicit optimality scope |
| `linked_witness_views` [4] | Checks a supplied projection and preserves an original witness through scripts | Discovery of projections and multi-source incidence values; exact joint-assignment semantics |

In particular, the new executable does not call those engines with the desired kinds supplied as input. It accepts only native action tables. Its complete finite certificates are generated afresh.

## 15. Reproduction and completion audit

The evidence archive supplies the discovery program, a generic depiction renderer, an independent example checker, source-only JSON inputs, generated certificates and view documents, numerical-cost checks, integration tests, and their results. The renderer generates two depictions of each function member and typed tables for every profile, inverse fiber, partition and correspondence; it takes no subject-specific diagram parameter. All executable files use the Python standard library.

From the extracted directory, `python run_all.py` regenerates every certificate, view document and check result. The corresponding individual commands are:

```bash
python q128_discover.py saturating.json saturating-certificate.json
python q128_discover.py --verify saturating.json saturating-certificate.json
python q128_discover.py cyclic.json cyclic-certificate.json
python q128_discover.py --verify cyclic.json cyclic-certificate.json
python q128_discover.py swaps.json swaps-certificate.json
python q128_discover.py --verify swaps.json swaps-certificate.json
python q128_render.py saturating.json saturating-certificate.json saturating-views.md
python counter_check.py
python cost_check.py
python -m unittest test_q128_discover.py
```

The source-only discovery program is the evidence for withholding the target kinds and maps. The semantic checker is the evidence for the emitted finite claims. The explicit induction and normal-form arguments establish the claims beyond the finite test sets. The cost checker establishes the numerical comparison only for the declared menu and tariff, not for all conceivable interfaces.

| Request obligation | Resolution |
|---|---|
| Effective source language; equality; operations; instantiation | §2 |
| Designer does not supply intermediate kinds, projections or diagrams | §§2–4 and source-only input in §9 |
| Derived member equality and independently checkable correspondences | §3 and emitted certificates |
| Several depictions versus several related members | §4 |
| Two correspondences with possible original witnesses retained | §§5, 7.2, 9.4 |
| Nonfunctional correspondence or justified refusal | Proposition 1; swap and counter counterexamples |
| Selection of complete collections; incomparable alternatives | Theorem 4 |
| Source, direct-answer, and best-single-summary comparisons | §§6, 11 |
| Construction, location, navigation, retention, reading, updates | §§6, 11 |
| Structural result beyond the finite gallery | Propositions 6–7, Theorem 8, packaging obstruction |
| Symmetry-related choices | §13 |
| Fresh subject with withheld target kinds/maps | §9 and independent checker |
| Law/question change | §§10–11 |
| A related member witnessed by several source data | §§8–9 |
| Constructive scope and minimum missing information | §§1–3, 13 |

### Sources

[1] Anthony Hart, pinned `discovered_readings/discovery.py`, commit `5a9bb1d`: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/tools/engines/discovered_readings/discovery.py>.

[2] Anthony Hart, pinned `auxiliary_objects/synthesize.py` and `choose.py`, commit `5a9bb1d`: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/tools/engines/auxiliary_objects/synthesize.py> and <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/tools/engines/auxiliary_objects/choose.py>.

[3] Anthony Hart, pinned `coherent_views/coherent.py`, commit `5a9bb1d`: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/tools/engines/coherent_views/coherent.py>.

[4] Anthony Hart, pinned `linked_witness_views/synth.py`, commit `5a9bb1d`: <https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/tools/engines/linked_witness_views/synth.py>.

[5] A. M. Turing, “On Computable Numbers, with an Application to the Entscheidungsproblem” (1936), especially the undecidability argument in §8 and application in §11: <https://www.cs.virginia.edu/~robins/Turing_Paper_1936.pdf>.

All finite numerical claims and displayed action/fiber tables in this document are independently reproducible from the supplied programs. General claims are accompanied by proofs; none is inferred solely from finite numerical testing.
