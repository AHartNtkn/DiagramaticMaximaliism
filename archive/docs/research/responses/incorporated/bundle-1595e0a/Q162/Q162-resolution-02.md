# Q162-request-02 — Resolution

## Result and scope

**A finite native lattice, together with a requirement that one of its operations remain independent at the marks, determines mandatory mark meanings. Its other operation then determines the interactions.** A bounded-contact test determines whether those meanings suffice. If they do not, the method searches for additional native predicates, reports a certified obstruction, or selects a reader-memory implementation under a different resource contract. A second intrinsic test certifies when a canonical greedy generator encoding is minimum in size, if independent updates may be relinquished.

This is a positive result for an explicitly recognizable class. It is not an optimum over every possible medium or every possible mathematical subject. The input is a set of opaque native labels and the two operation tables, plus the declared access contract. The input does not name primes, pair-connectivity tests, geometric points, sufficient messages, intermediate values, a circuit, or a dependency graph. The same compiler derives its decisions for divisor arithmetic, equivalence relations, finite convex closure, and a vector-subspace example.

The deliverable consists of this proof, a complete compiler, independent native generators and audits, generated figures, and a standalone reader. The checkable answer is the conjunction of the theorems and executable checks below; it does not depend on the reader recognizing the subjects from their labels.

### What the designer supplies and what is derived

| Supplied requirement or resource | Derived choice |
|---|---|
| Finite native states, native meet and join, later operations and questions | Order, irreducible elements, meanings of the necessary predicates |
| Which operation must act independently on completed marks | Orientation of the construction; the dual orientation may use entirely different predicates |
| Binary marks, or ordered rails whose local operation is minimum | Minimum number of binary predicates; minimum number of rails and a certificate |
| Maximum simultaneous premise count; permitted persistent native facts | Required contacts, sound rule meanings, least sufficient arity, missing-fact witnesses |
| Whether additional native predicates are permitted | Minimum number of extra binary predicates within the stated gate architecture, by complete finite search |
| Whether a reader may carry a conjunction and an address cursor | A sequential scan implementation instead of wider contacts or persistent helper predicates |
| Whether independent meet is still required after recoding | An exchange-certified minimum generator code, its native decoding and maintenance obligations |
| Physical distance, crossing, fan-out, memory, and addressing costs | A realizable layout, routing and an explicit cost ledger; no claim of universally shortest wiring |
| A public tie order | One selected chain cover, helper set, and canonical basis among equally admissible choices |

The role of the independence requirement is substantive. The method is not allowed to choose a single large mark denoting the entire native state and silently call that a decomposition. Conversely, when the requirement is removed, that one-mark implementation is a legitimate competitor and is charged as such.

## 1. Native and access contract

Let \(L\) be a finite nonempty set, with supplied tables for \(\wedge\) and \(\vee\). The compiler checks commutativity, associativity, idempotence and absorption. A failure supplies the offending table entries and stops this construction. When the checks pass,

\[
x\le y\quad\Longleftrightarrow\quad x\wedge y=x
\]

is the native order. The least and greatest elements, all comparisons, and all later constructions are obtained from these tables.

Initially require meet to act independently: each completed binary mark has a fixed meaning \(b_i:L\to\{0,1\}\), and a fixed local table computes \(b_i(x\wedge y)\) from \(b_i(x),b_i(y)\). The combined code must distinguish all native states. No mutable controller is hidden in a mark. For an ordered rail, replace the two-element alphabet by a finite chain and require local minimum. To retain native join instead, exchange the two input operation tables and apply the identical construction.

The other operation may use a drawing of contacts between derived predicates. A positive contact tests at most \(k\) asserted native facts and asserts a universally valid consequence. The contact has no changing semantic role. Repeated firing, arbitrary order and feedback through stored facts are permitted. Extra reader memory, a changing program state, negative information about a completed operand, and arbitrary nonlinear recodings are different resources; they are admitted only in the comparisons that explicitly include them.

There are three separate levels of evidence:

1. An exact minimum for independent binary predicates and rails.
2. An exact feasibility and arity theorem for fixed native predicates and universally sound positive contacts, including cyclic feedback.
3. Communication and probe lower bounds that allow arbitrary deterministic interaction, preprocessing and local computation under the specified boundary or query contract.

The second claim must not be substituted for the third.

The completed native board and the operand-independent compiled schema persist between uses. Per-operation controller state is reset. Any retained native state identifier, duplicate view, previous-query cache or computation history is additional persistent information and is charged explicitly. In particular, the fresh-code query lower bounds below give the reader the code and static schema, not its hidden native state identifier.

## 2. The subject forces the elementary meanings

Write \(J=J(L)\) for the nonbottom join-irreducible native elements. Equivalently, \(j\in J\) has a unique greatest proper predecessor \(j_*\). Define

\[
e(x)=\{j\in J:j\le x\},\qquad q_a(x)=[a\le x].
\]

### Theorem 1: every faithful independent binary meet encoding uses every \(q_j\)

For a nonconstant independent binary coordinate, source commutativity, associativity and idempotence force its local table to be one of the two orders on a two-element chain. Reverse the coordinate labels if necessary. Its true set is then nonempty, upward closed and closed under meet. Since \(L\) is finite, it is the principal filter generated by its meet:

\[
b(x)=1\quad\Longleftrightarrow\quad a\le x
\]

for a unique \(a>\bot\).

Faithfulness must distinguish \(j\) from \(j_*\). A threshold doing so satisfies \(a\le j\) and \(a\nleq j_*\). Every \(a<j\) lies below \(j_*\), so \(a=j\). Therefore every \(q_j\) is mandatory. Conversely every native element is the join of the join-irreducibles below it: a minimal counterexample would be nonirreducible and hence a join of two strictly smaller elements, each already a join of irreducibles, a contradiction. Thus the \(J\)-code is faithful. It uses exactly \(|J|\) binary marks, the minimum. Every minimum encoding has these meanings, up to mark permutation and reversal of binary labels.

This is a structural restriction on *all* independent binary encodings, not an assumption that the designer supplies suitable predicates. It also classifies every allowed additional binary mark: it must be some \(q_a\), \(a>\bot\).

### Rails and their certificate

If \(j_1<\cdots<j_t\), the values of \(q_{j_1},\ldots,q_{j_t}\) on any completed state form an initial segment. One graduated rail with heights \(0,\ldots,t\) stores them, and meet is minimum height. A chain cover of \(J\) therefore gives a drawing of rails.

Conversely, threshold tests on any meet-preserving finite chain coordinate are principal filters whose generators form a chain in \(L\). Since every \(q_j\) remains mandatory, incomparable members of \(J\) require distinct rails. The compiler obtains a minimum chain cover by bipartite matching and exports an antichain of the same size. Checking that every predicate appears in one chain and that the certificate is an antichain proves the reported minimum without trusting the matching implementation.

These predicate and rail facts are established finite-lattice mathematics and are already close to the project's Q150 result [1]. They are the starting point here, not the claimed resolution by themselves.

### Why independent action for both operations can fail

For binary or chain coordinates preserving both operations, \(L\) embeds as a lattice into a product of chains and is distributive. Conversely, in a finite distributive lattice every join-irreducible is join-prime: from

\[
j\le x\vee y,\qquad
j=(j\wedge x)\vee(j\wedge y)
\]

irreducibility gives \(j\le x\) or \(j\le y\). Hence the \(J\)-code uses intersection for meet and union for join. This proves the exact criterion for independent min/max on such coordinates.

The partition example has a stronger obstruction, even if arbitrary local tables and finite alphabets are allowed. For \(n\ge3\), the partition lattice \(\Pi_n\) has no proper nontrivial lattice congruence. To see this, a nontrivial congruence gives comparable \(P<Q\): from incomparable related states, meet both with either one to obtain a related proper comparable pair. A pair merged by \(Q\) but not by \(P\), followed by meet with its pair-atom \(a_{ij}\), gives \(0\sim a_{ij}\). For a third terminal \(k\), join with \(a_{ik}\) and meet with \(a_{jk}\) gives \(0\sim a_{jk}\); the same calculation gives \(0\sim a_{ik}\). Repetition reaches every pair-atom. Every partition is a join of pair-atoms, so the congruence is universal.

The equality relation induced by any coordinate preserving both operations is a congruence. Thus every nonconstant such coordinate is injective and needs at least \(|\Pi_n|\) values. Any number of smaller independent parts fails. Interaction, or a part capable of storing the entire native partition, is necessary under this broader contract.

## 3. Deriving the organization and the meaning of interaction

For a set \(S\subseteq J\), derive

\[
c(S)=e\!\left(\bigvee_{j\in S}j\right).
\]

The empty join is \(\bot\). This is a closure operator, and \(e\) is a bijection from native states to its closed sets:

\[
e(x\wedge y)=e(x)\cap e(y),\qquad
e(x\vee y)=c(e(x)\cup e(y)).
\]

The standard lattice-to-closure correspondence and the derivation of implicational bases are existing results [2,3]. In particular, the ordered-direct D-basis already derives efficient implications from a finite lattice; it is a stronger precedent than merely possessing a Horn rule interpreter. Here we need an additional, explicit question: which implication arities are realizable under the physical contact budget, and what changes of native meaning or reader state repair a failed budget?

### Theorem 2: an exact contact-arity criterion with feedback

For every \(k\), derive all implications

\[
P\longrightarrow j,\qquad |P|\le k,\quad j\in c(P)\setminus P .
\]

Let \(c_k(S)\) be their least fixed point starting at \(S\). The implementation omits a conclusion when a proper subpremise already entails it; iterating the retained rules has the same fixed point as iterating every sound rule.

There exists an architecture computing native closure correctly on **every partial-fact seed**, using universally sound positive contacts each reading at most \(k\) of these fixed predicates, **if and only if** \(c_k=c\). The proof has two directions.

* Every derived implication is sound because the join of its premises is below every native state satisfying those premises. Iteration therefore never asserts a false native fact.
* Any permitted contact has a premise set \(P\) of size at most \(k\). Universal soundness forces its asserted fact to belong to \(c(P)\); otherwise \(\bigvee P\) is a native counterexample. Its action is consequently included in the derived rule system. Every sequence, including feedback and cycles, stays within \(c_k(S)\). A missing fact in a \(c_k\)-fixed point defeats every permitted schedule and every subset of permitted contacts.

Saturation terminates after at most \(|J|\) fact activations. A failed test exports the seed, the stable available facts, a native state requiring more facts, and at least one missing predicate. A successful test exports the actual contact incidence and native reasons for every rule.

The theorem does not forbid a reader from computing a conjunction sequentially. That reader carries an additional, changing intermediate value and is assessed separately in Section 6. Negative tests do not add power if a contact must be sound on *every partial certificate board*: absence of a fact can mean only “not yet established.” Negative tests on complete input states or a controller that remembers earlier tests are stronger models.

### Completed states and working states have different semantics

At rest, a lit mark means \(j\le x\), and an unlit mark means \(j\nleq x\), for the uniquely decoded native state \(x\).

During a join, a lit mark means “\(j\le x\vee y\) has been established.” An unlit mark has no negative native meaning. A rule makes a new true proposition available at its derived address. Only after closure is complete does the board again have the complete native-state interpretation. On a rail, raising a threshold makes all its lower thresholds true simultaneously; each is sound.

Every completed operation restores the exact code invariant. Thus any finite sequence of meet, join, and legal queries remains available by induction, using the output code as the next input. A reader may not treat a partly saturated board as the finished result.

### Checking every seed without enumerating every subset

Let \(K\) be the closure generated by the selected rules and let \(A\) be any selected threshold vocabulary, including helpers. It suffices to check:

\[
K(\{a\})=e_A(a)\quad(a\in A),\qquad
K(e_A(x)\cup e_A(y))=e_A(x\vee y)\quad(x,y\in L).
\]

The closure identity \(K(K(S)\cup T)=K(S\cup T)\), followed by induction over a finite list of thresholds, proves \(K(S)=e_A(\bigvee S)\) for every seed. For arity at least one all sound unary implications already establish the singleton condition. The compiler checks the condition explicitly.

The distinction matters at arity zero. Divisor codes are downward-closed threshold sets; unions of two valid codes are already valid, although an arbitrary singleton prime-power fact may need its lower thresholds supplied. Therefore the compiler reports **both** minimum raw-seed closure arity and minimum arity for the additional native operation on complete operands. They are respectively 1 and 0 for the divisor cases used here.

## 4. Deriving additional native information

Suppose \(k\) is insufficient and additional meet-local binary marks are allowed. By Theorem 1 every candidate is \(q_a\) for some nonbottom native \(a\). The compiler enumerates subsets of the nonirreducible native elements, in increasing cardinality. For each it derives the bounded-arity rules again and runs the complete test above.

The first success is a minimum number of additional binary predicates among all fixed native-threshold architectures with this arity. This is finite exact search, with a structural search space derived from the native law. It is not a polynomial-time claim and not a minimum wire-count claim. A user-imposed search limit that is exhausted yields a bounded-search result, not a proof that every larger encoding fails.

For \(k\ge2\), unrestricted helper search always has a finite successful endpoint: use every nonbottom native threshold. Include \(q_a,q_b\to q_{a\vee b}\) and the unary order implications. Repeated binary joining of the asserted native thresholds establishes their native join, and unary implications establish every threshold below it. Thus at most \(|L|-1-|J|\) additional predicates suffice. For a failing unary budget, adding meet-local thresholds cannot repair a nonlocal join: every unary consequence descends from a fact already true in one operand and is therefore true in that same operand. It cannot establish a fact that becomes true only after combining both operands. Wider contacts or reader state are then necessary within this contract.

These are persistent native facts, not unexplained Boolean conjunction registers. Each is loaded as \(q_a(x)\) on a fresh operand, updated by coordinatewise meet, and restored by closure after join. They remain meaningful for subsequent uses. The helper optimum counts additional binary predicates, not new independent information or necessarily new rails: a comparable helper can occupy an additional graduation on an existing rail.

### A growing family with an exact helper lower bound

Take \(r\ge3\) vertices \(V=\{v_1,\ldots,v_r\}\) of a simplex and one strictly interior point \(p\). Native states are the subsets of \(E=V\cup\{p\}\) closed under convex hull relative to \(E\). Exactly one subset is not closed: \(V\). Meet is intersection; join is relative convex hull of union. Thus

\[
|L|=2^{r+1}-1,\quad J=\{\{u\}:u\in E\},\quad
c(S)=S\cup\{p:V\subseteq S\}.
\]

The native table, not coordinates or a supplied hyperedge, is the compiler input. It derives the one substantive implication \(V\to p\).

No smaller positive premise can first establish \(p\) from \(V\): every proper vertex subset is itself a native state without \(p\). Hence the minimum arity without helpers is \(r\), including every feedback schedule. The failing seed is a union of two valid proper vertex subsets, so it is an actual binary-operation obstruction.

With binary contacts, exactly \(r-2\) additional threshold predicates suffice and are necessary. For sufficiency, introduce

\[
h_i(x)=[\{v_1,\ldots,v_i\}\subseteq x],\qquad 2\le i\le r-1,
\]

and use binary conjunction steps from \(v_1,v_2\) through these prefix meanings, finally deriving \(p\), together with the unary order implications from each helper to its vertex thresholds and lower helpers. These also restore complete codes from arbitrary raw helper seeds.

For necessity, start from the \(r\) atom codes. Every nonirreducible helper is initially false. Consider the first activation of \(p\) and the earlier first activations needed for it. Soundness requires all \(r\) distinct vertex inputs: a derivation using only a proper subset would incorrectly assert \(p\) in that native closed subset. This acyclic first-activation graph has \(r\) input vertices and \(t\) internal activations, all leading to the final activation. It has at least \(r+t-1\) edges and at most \(2t\), so \(t\ge r-1\). At most \(h+1\) internal activations are available from \(h\) helpers and \(p\), giving \(h\ge r-2\). Cyclic wiring does not evade the acyclic order of first activations.

This also bounds architectures required to operate only on *completed pairs*. If the same rule closure is correct on all \(e_A(x)\cup e_A(y)\), its closure identity allows successive joins of the atom codes. Their union is exactly the initial vertex seed. Prepared helper values on some operand pairs therefore do not escape the bound.

A sequential reader with an accumulator is a different permitted repair, proved and charged below.

## 5. An intrinsic test for changing the encoding

The closure system supplies a further design decision. Test the exchange law

\[
q\in c(F\cup\{p\})\setminus F
\quad\Longrightarrow\quad
p\in c(F\cup\{q\}),
\]

for every native closed set \(F=e(x)\) and every two predicates \(p,q\). Checking closed \(F\) suffices by idempotence. This requires at most \(|L||J|^2\) tests using the source tables. If it succeeds, the closure is a matroid closure.

Fix the public predicate order. For a native state \(x\), scan its true predicates in that order and append a predicate only if it is not in the closure of the previously appended predicates. The resulting ordered list \(B(x)\) generates \(x\). Exchange proves the replacement property: if \(b\in c(A\cup\{a\})\setminus c(A)\), then \(c(A\cup\{a\})=c(A\cup\{b\})\).

To prove minimum size, start with any generating list \(T\) of \(x\), and insert the greedy elements in order while preserving its length and generated state. At a step, the new greedy element \(b\) is not generated by the already inserted prefix. List the remaining elements of \(T\); there is a first one \(a\) whose addition makes \(b\) derivable. Exchange permits replacing \(a\) by \(b\), with the earlier remaining elements retained, without changing the closure of the full list. Each greedy element therefore needs a distinct position in \(T\). Hence \(|B(x)|\le|T|\). The greedy list itself generates \(x\), so it is minimum. The same argument applied to any irredundant generating list proves equal size of bases.

The algorithm chooses one list per native state. Since closure of the list recovers that state, \(x\mapsto B(x)\) is a bijection onto the set of these **canonical** lists. Arbitrary bases would be multiple stored codes for the same state, and would require an explicit equivalence relation instead.

This branch changes the meaning and format of the drawing. It stores generator identifiers, not one truth value for every native predicate. For partitions, the generators form a forest; for subspaces of \(\mathbb F_2^3\), they form a linearly independent set. Both conclusions follow from the same exchange test and greedy procedure. The compiler does not call a graph-specific or vector-specific basis adapter.

This list format does not in general preserve independent meet; the emitted partition and subspace lists fail the independent-slot test, with native counterexamples exported. To compute meet, recover both closed predicate sets, intersect them, and canonicalize the result. To compute join, generate the closure of the two lists and then scan the **whole public predicate order** to canonicalize. Greedy reduction of the two old lists alone is insufficient: with edge order \(12<13<23\), the canonical bases \(\{23\}\) and \(\{13\}\) join to the block \(123\), whose canonical basis is \(\{12,13\}\). The identifier \(12\) was absent from both lists.

Thus the method offers this alternative only when the continuing-use contract allows its decoding and canonicalization costs. It does not claim that fewer listed generators imply less total storage or faster queries. An identifier uses \(\lceil\log_2(|J|+1)\rceil\) bits if a fixed-length list uses an additional blank symbol; the list positions, static order, and native interpretation are also stored.

For \(\Pi_6\), five padded identifier slots over 16 symbols use 20 bits, exceeding the 15 dense pair bits. Generator count and binary storage are different measures. Other formats, such as maintained block labels, can support cheap pair questions while changing update and indexing costs; no lower bound for the specified list is asserted for every sparse native encoding.

Exchange failure is explicit. For divisors with a square factor, \(p\in c(\{p^2\})\) but \(p^2\notin c(\{p\})\). For the simplex example take \(F=V\setminus\{v_r\}\): adding \(v_r\) establishes \(p\), while adding \(p\) cannot establish the extreme vertex \(v_r\). These failures select rails or fixed facts rather than asserting an unavailable matroid basis theorem.

Failure of exchange does not prove that generator codes are impossible. Every finite closure permits a canonical minimum generator choice by finite search, and a deterministic pruning procedure can select an irredundant list. What exchange supplies here is the minimum-cardinality guarantee for the specified greedy procedure and the equal-size basis theorem. For example, outside exchange, greedily appending \(p\) and then \(p^2\) leaves a redundant first generator.

## 6. A physical drawing and an executable access discipline

The semantic incidence structure is now output, not input: predicate addresses, chains, implication premises, conclusions, helper meanings, and their required contacts. A layout still needs an explicit medium. The supplied artifacts use the following reproducible construction.

### Rail board and routed contact version

Put rail \(i\) on vertical line \(x=3i\), with threshold \(t\) at height \(y=2t\). Put each derived rule on its own row below the rails. Its horizontal position is a median of the positions of its incident predicate taps. Draw an insulated rectilinear route from every premise tap to its rule and from the rule to every conclusion tap. The layout file records every endpoint, route projection and projected length. A crossing is not a contact.

The physical assumptions are: state latches or movable indicators; AND contacts of the declared arity; an assertion can only raise a latch; fan-out and insulated crossings are available and charged; and finite propagation with fair evaluation. A rule with several conclusions may use several output contacts. For a rule at \((x_g,y_g)\) and tap \((x_i,y_i)\), its projected rectilinear centerline length is

\[
|x_i-x_g|+|y_i-y_g|.
\]

The median minimizes the horizontal sum for that already assigned rule row. Coincident projections denote separately insulated route bundles. Each premise uses a distinct input port at its rule; port separation, wire thickness, crossings and fan-out require the medium's additional space and costs. The exported length is therefore a geometric projection term, not the complete bill for a manufactured circuit. No minimum total area, global route length, number of crossings, or number of gates is claimed. If the medium forbids crossings or some contacts, this layout is not automatically feasible: those are additional constraints to test or route around, with the added contacts and distance charged. The sequential reader below supplies an executable realization without requiring a manufactured wire network.

For a fresh operation, load two completed operand boards. Use aligned local minimum for retained meet; for the other operation initialize the result to coordinatewise maximum and enable the derived closure contacts. Each new assertion has the exact native meaning proved in Section 3. Disable closure when operating on the retained meet. The result is ready after quiescence, or after the public conservative bound of as many synchronous activation rounds as there are predicate positions. A reader implementing scans performs one additional no-change scan to certify completion.

The images and reader display the rails and the currently used rule separately to keep the actual values legible. The exported full incidence and routing data, rather than an omitted picture of all wires, specifies the complete physical construction.

### Reader version with carried memory

A manual or sequential implementation may inspect a rule's addressed premises one by one, carry their conjunction, then visit the conclusion. Its carried bit has a precise temporary meaning: “all premises already inspected for this rule are asserted.” It also needs the rule identifier and a position in the premise list. This controller state is additional to the persistent native board.

The generic scan evaluates the derived finite rule list until no fact changes. It is executable for every compiled case and makes each intermediate fact available at its fixed native address. Its rule-selection control and carried conjunction are charged. The memoryless-contact arity lower bound does **not** constrain this implementation.

The provided interface additionally retains enabled-rule identifiers, an execution trace and a decoded result identifier for explicit reuse. These are visible reader/controller aids. They are not evidence that the interface itself uses only memoryless contacts, and they are not supplied to the fresh-code query lower bound.

For the simplex family the same native implication \(V\to p\) has three concrete realizations:

| Access contract | Derived implementation | Additional resource |
|---|---|---|
| \(r\) simultaneous premise ports | One implication testing the \(r\) vertex facts | \(r\) input contacts and their routes |
| Two premise ports, fixed native helper predicates | A binary chain through \(r-2\) derived subset thresholds | Exactly \(r-2\) additional binary predicates; loads and maintenance |
| One-at-a-time reads with carried memory | Scan the \(r\) vertex addresses, carrying their conjunction | One carried Boolean plus a cursor/program position; \(r\) worst-case vertex reads |

The last probe count is optimal even with adaptive reading and feedback: on the all-present vertex input, omitting any vertex read leaves an indistinguishable input with that vertex absent, whose native answer for \(p\) changes. The cursor needs \(\lceil\log_2(r+1)\rceil\) bits if stored numerically; a physical cursor uses \(r+1\) distinguishable positions instead. An external operator remembering the position is not free memory.

### Costs on fresh operands and subsequent use

The following ledger separates quantities that cannot be combined without supplied prices.

| Stage | Explicit charge |
|---|---|
| Source preparation | Read both \(\lvert L\rvert\times\lvert L\rvert\) native tables; verify laws; derive order, predicates, matching, rules, encodings and query tables. The supplied verifier checks \(2\lvert L\rvert^3\) associativity instances. |
| Native input recognition | Parse or identify the fresh native state. The reader's menu supplies its state index; that convenience is not a zero-cost parser for another input format. |
| Code preparation | Evaluate the selected native predicates, or read a prepared code row and write the rails. A complete table of \(N\) codes with \(m\) binary predicates uses \(Nm\) stored binary values, in addition to its index. |
| Obtaining each premise | Read its identified rail/threshold; charge the address or printed index, transport distance, and any carried value. |
| Initialization | Obtain both input coordinates and write their minimum or maximum. The interpreter reports \(2R\) input rail reads and at most \(R\) initial writes for \(R\) rails. |
| Closure | Count every guard test, premise read, native fact activation, scan, and route traversal. Failed guards are not free. |
| Completion | Establish a fixed point by the declared bound, quiescence mechanism, or a complete no-change scan. |
| Native recovery | Decode a closed code by joining its asserted native predicates, or by a prepared inverse table. A source-level answer still requires emitting the native value in its requested form. |
| Subsequent queries | Charge the query's coordinate probes, locating those coordinates, and any native reconstruction. A single probe does not mean zero address or travel cost. |
| Duplicate views | Pay for every extra stored encoding and its initialization. After each native operation, update it or explicitly mark it stale and pay later conversion before reading it. |

The table-based compiler intentionally pays substantial preparation. Enumeration of bounded-size premises takes \(\sum_{i=1}^{k}\binom{m}{i}\) candidates before the antichain and redundancy tests; helper search can be exponential in \(|L|\). The construction is a derivation and a certificate, not a claim that enumerating native tables is competitive with a specialized symbolic algorithm on large implicit inputs.

### Identifying a mark is a separate operation

Suppose \(m\) distinct known native predicate labels occupy \(m\) positions in an unknown permutation. Locating a requested label can require \(m-1\) label inspections: with two uninspected positions left, exchanging their labels preserves all observations but changes the requested address. After \(m-1\) inspections the last label is inferable; reading its stored value still requires the value access. Changing only one stored fact can therefore involve a linear label search.

Alternatively, construct a label-to-address directory by inspecting the layout. In a fixed public label order its address entries use \(m\lceil\log_2m\rceil\) bits, plus any needed label storage. One full layout scan builds it; relayout requires updating it. The compiled drawings use an explicit static index of precisely this kind. It removes repeated discovery of the permutation, while address decoding and travel to the chosen position remain.

For example, a reader starting at the origin and returning there after each threshold read at \((3i,2t)\) travels exactly \(2(3i+2t)\) coordinate units for that read in the stated rectilinear access model. The sum over its addressed reads is an explicit attainable travel bound; choosing a better route is a separate optimization. This distinguishes a cheap logical assertion from uncharged access to a distant or unidentified mark.

## 7. Independently specified native cases

The native source generator implements the operations before invoking the organizer. It then scrambles native indices and replaces every label with an opaque token. The organizer receives only that table data and the common access fields. A separate audit map supplies ordinary mathematical names for the figures and traces.

### Divisors: arithmetic yields independent graduated rails

For \(D=\prod_{i=1}^{s}p_i^{a_i}\), order divisors by divisibility, take meet to be gcd and join to be lcm. The join-irreducibles are precisely

\[
p_i,p_i^2,\ldots,p_i^{a_i}.
\]

Indeed a prime power cannot be an lcm of two strictly smaller divisors, while a divisor with at least two prime factors is the lcm of its proper prime-power factors. The derived order consists of \(s\) disjoint chains. Thus \(\sum_i a_i\) binary predicates pack into exactly \(s\) rails, and the value on rail \(i\) is the exponent of \(p_i\).

Both native operations are local: gcd takes minimum and lcm maximum. A new lcm result needs no cross-rail closure. Unary implications merely express that a taller rail exposes its lower thresholds.

For \(D=72\), the compiler derives five thresholds and two rails. In native notation the demonstrated history is

\[
36\vee24=72,\qquad72\wedge18=18,\qquad18\vee8=72,
\]

or, in exponent order \((2,3)\),

\[
(2,2)\mathbin{\max}(3,1)=(3,2),\quad
(3,2)\mathbin{\min}(1,2)=(1,2),\quad
(1,2)\mathbin{\max}(3,0)=(3,2).
\]

The compiler can exchange the two rail positions without changing these meanings. Fresh loading from an integer requires factor valuations or a native lookup; recovering the integer requires the product of the indicated powers. Those costs are not eliminated by the drawing.

### Partitions: the same derivation yields transitivity contacts

Let \(\Pi_n\) be the equivalence relations on \(n\) named terminals, ordered by refinement. Meet is intersection of relations. Join is the least equivalence relation extending their union.

The join-irreducibles are exactly the partitions merging one pair and leaving all other terminals separate. Every partition is the join of its within-block pair merges. Distinct pair-atoms are incomparable, so the forced meet-local code has \(\binom n2\) binary rails. Its predicate for \(ij\) means that \(i,j\) lie in the same native block.

The compiler derives the triangle implications

\[
ij,\ jk\longrightarrow ik
\]

with all three conclusions for every unordered triple. These binary interactions establish transitive closure: along a path, combine its already established prefix connection with the next edge. Conversely, sound unary implications cannot derive the missing third pair from two different pair-atoms. For \(n\ge3\), the minimum required arity is 2. There are \(3\binom n3\) individual triangle implications in this emitted minimal-premise basis.

A long path can be a large minimal premise for a particular endpoint connection, while binary triangle rules still establish that connection through other native pair facts. Consequently **maximum minimal-premise size is not the required interaction arity**. The fixed-point test, which permits feedback and native intermediate predicates, is essential.

Exchange holds: these are the flats of the complete-graph cycle matroid. Directly, if an edge joins two previously distinct blocks, every newly established edge joins those same blocks, and either edge induces the same merger. The generic greedy alternative therefore produces a forest with \(n-b\) edges for a partition with \(b\) blocks. A list of these edges can be smaller than the dense pair code, but a selected pair question now requires connectivity work and meet requires recovery and canonicalization.

### Convex closure: a different native law changes the needed organization

The simplex family in Section 4 has no transitivity intermediates among its mandatory singleton predicates. The compiler therefore derives an \(r\)-premise requirement and, under binary access, \(r-2\) native subset helpers. For \(r=3\), it adds one helper; for \(r=4\), two. This is a different combining law and a different interaction architecture derived from the same table-only procedure.

The native sequence for \(r=4\) starts with \(\{v_1,v_3\}\) and joins \(\{v_2,v_4\}\). Their union establishes all vertices; the derived helper thresholds then establish \(p\), yielding \(E\). Meeting with \(\{v_1,v_4,p\}\) retains those points and clears both helper thresholds. A later join with \(\{v_2\}\) yields \(\{v_1,v_2,v_4,p\}\), establishing the first helper without inventing \(v_3\). Finally, meeting with \(\{v_2,v_3\}\) yields \(\{v_2\}\). The exact generated inputs and rule activations are included in the trace data.

### An additional law: vector subspaces

For the 16 subspaces of \(\mathbb F_2^3\), meet is intersection and join is linear span of union. The opaque-table compiler derives the seven nonzero one-dimensional subspaces as predicates. Distinct \(u,v\) imply \(u+v\), giving 21 binary implication conclusions. The exchange test passes and the same greedy procedure derives bases of size at most 3.

The native generator computes spans by XOR enumeration. The organizer never calls that routine; it sees only the resulting operation tables. This example is not the affine communication compiler in new notation: the stored native states are subspaces, their operations are intersection and span, and the derived marks are subspace-membership predicates.

### Growing-case decisions

| Native family | Forced binary predicates | Minimum rails | Additional native-operation arity | Exchange / generator alternative |
|---|---:|---:|---:|---|
| Divisors of \(\prod p_i^{a_i}\) | \(\sum a_i\) | number of primes | 0 | Fails if any \(a_i>1\) |
| Partitions \(\Pi_n,\ n\ge3\), meet retained | \(\binom n2\) | \(\binom n2\) | 2 | Passes; canonical forest |
| Simplex vertices plus interior point, \(r\ge3\) | \(r+1\) | \(r+1\) | \(r\), or 2 with \(r-2\) helper predicates | Fails |
| Subspaces of \(\mathbb F_2^3\) | 7 | 7 | 2 | Passes; canonical linear basis |

All counts in this table are proved above and checked on the supplied finite instances. The second case does not receive a bespoke semantic translation. It receives the same tests for irreducibility, order, sound implication, fixed-point completeness, and exchange.

## 8. A later use changes the preferred encoding

Apply the compiler to the dual of \(\Pi_n\), requiring native join to act independently. Its mandatory native thresholds are the meet-irreducibles of the original lattice, exactly the unordered nontrivial bipartitions \(C\). To prove the latter statement, a partition with at least three blocks is the meet of two strictly coarser partitions: merge two of three blocks in one and a different two in the other. A two-block partition has only the one-block partition strictly above it and is therefore meet-irreducible.

There are \(2^{n-1}-1\) such cuts. The emitted bit is

\[
q_C(P)=[P\le C]=[\text{every block of }P\text{ lies on one side of }C].
\]

It has the exact local rule

\[
q_C(P\vee Q)=q_C(P)\wedge q_C(Q).
\]

Reversing all bit labels would give crossing-cut predicates with local OR; the executable uses the refinement convention above. The change eliminates the closure interaction for native join. These predicate counts and the dual local law are already in Q150 [1]. The continuing-use cost is the further issue.

### Theorem 3: a selected native pair query costs \(2^{n-2}\) adaptive probes in the minimum cut code

For distinct \(s,t\),

\[
s\sim_P t
\quad\Longleftrightarrow\quad
q_C(P)=0\text{ for every cut }C\text{ separating }s,t.
\]

If they belong to one block, that block crosses every separating cut. If they belong to distinct blocks, place whole blocks on opposite sides to obtain a separating cut refined by \(P\). There are \(2^{n-2}\) separating unordered cuts: fix \(s\) on the first side and \(t\) on the second, and choose a side for each other terminal.

This gives an upper bound by inspecting those predicates. For the lower bound consider the top partition, whose cut code is all zero. For each separating cut \(C\), the native two-block partition \(C\) has exactly one true cut predicate, its own; every other cut predicate is zero. If an adaptive reader fails to inspect that coordinate on the top input, its entire observed history is identical on \(C\), although the native pair answer is opposite. It must therefore inspect all \(2^{n-2}\) separating coordinates.

This proof respects correlations between valid codewords. It does not assume that the exponential set of cut bits varies independently. It permits arbitrary adaptive reading and memory, but no additional state-dependent cache supplied with the fresh code.

In the meet-local pair code the same query takes one addressed probe. Thus for a fresh \(\Pi_6\) operand the two minimum codes have 15 versus 31 predicates and pair-query costs 1 versus 16. Native join is independent only in the latter; native meet is independent in the former. A forest code supplies a third, smaller-generator alternative if the user accepts connectivity reading and nonlocal meet.

The separate query planner receives only a code table and a native query-output vector. It derives an optimal adaptive decision tree by

\[
D(S)=
\begin{cases}
0,&\text{the query is constant on the remaining native states }S,\\
1+\min_i\max_v D(\{x\in S:e_i(x)=v\}),&\text{otherwise},
\end{cases}
\]

excluding coordinates constant on \(S\). Every first probe chooses some \(i\), and each observed value restricts the possible native states to the corresponding branch, proving the recurrence against all adaptive scalar-reading strategies. It reports the program nodes and pointers, as well as its probe optimum.

On all six selected-pair questions in \(\Pi_4\), the exact planner returns 1 for the pair code and 4 for the cut code. Its other checks distinguish binary threshold probes from ordinal rail reads: recovering a divisor of 72 needs 4 worst-case adaptive binary threshold probes, but only 2 ordinal rail reads. The prepared alphabets and larger observation per rail are charged. This finite query search is a comparison baseline, not the organizational transfer theorem.

### When duplication or remembered context changes that answer

Keeping both partition codes permits either retained local operation to begin in its favorable code, but both versions must be synchronized before any later use. Keeping the native partition identifier also makes later query-table lookup possible, at the cost of an additional persistent state value and its maintenance. The fresh-cut-code probe theorem no longer applies if either is supplied for free.

Likewise, a completed operation may have already computed the selected answer. Retaining that answer is a valid cache for that query. It does not answer an independently chosen later query without the corresponding additional information. The design decision compares the full continuing-use history and conversion costs, not merely the final overlay.

## 9. Boundary information: distinguish summaries from interaction

The source-derived gates explain which native facts must cooperate. To place that cooperation across separate physical regions, communication bounds answer a different question. Count every channel bit and every distinguishable reader state crossing the boundary. Silence, timing, stopping, address selection and message boundaries cannot carry uncharged information.

### The requested parity/INDEX discriminator

Let Alice have \(x\in\{0,1\}^n\), \(n\ge1\), and let Bob produce the answer.

* For total parity, Alice computes parity and sends one bit. Zero bits cannot distinguish even and odd inputs, so one bit is exact.
* For a private index \(i\), any fixed one-way summary must distinguish all \(2^n\) strings. Two strings with the same summary but a different coordinate give a failing query. Exactly \(n\) one-way bits are necessary and sufficient.
* With a return channel, Bob may send \(i\) in \(\lceil\log_2 n\rceil\) bits and receive the selected bit. Alice must still locate and read the coordinate.

The distinction and the one-way INDEX lower bound are standard communication-complexity results [5]. The following gives the exact deterministic directional-capacity region, including interactive protocols.

Let the public protocol be a finite bit tree, with at most \(a\) Alice-to-Bob bits and \(b\) Bob-to-Alice bits along every permitted path. The next speaker and termination are determined by the public transcript. Then

\[
\boxed{a\,2^b\ge n}
\]

is necessary and sufficient for exact INDEX.

For necessity, Alice simulates her response stream for each of the \(2^b\) possible padded Bob bit strings, padding her stream to \(a\) bits. This is a one-way table of \(a2^b\) bits. Bob reconstructs the original protocol: after each prefix he has sent, choose any completion of that prefix and read Alice's next response at its public position. Causality makes the response prefix independent of the unconsumed future Bob bits. The one-way \(n\)-bit lower bound gives the inequality.

For sufficiency, partition the indices into at most \(2^b\) groups, each of size at most \(a\). Bob sends the group identifier, Alice sends that group's padded bit block, and Bob reads his selected position. Thus the same bound covers partial context as well as no return channel or a full index.

Fixed directional capacities are the measure here. A different cost for variable-length dialogue, latency, travel, or direction changes requires its own accounting. The relation of asymmetric communication to data-structure probing is established prior work [6]; it does not make physical addressing free.

For \(q\) later queries to an unchanged operand, returning each address pays approximately \(q(\lceil\log_2n\rceil+1)\) channel bits plus \(q\) location/read costs. Mirroring the \(n\) bits pays \(n\) initial channel bits, \(n\) local stored bits and subsequent local access. If the operand changes, charge refresh or an update protocol. These explicit terms, with the designer's prices, determine the preferable placement. No universal ranking is asserted.

### A native lower bound that arbitrary feedback cannot remove

Use \(m+2\) partition terminals \(s,t,u_1,\ldots,u_m\). Alice's native partition has block

\[
\{s\}\cup\{u_i:x_i=1\},
\]

with every other terminal separate. Bob's has block

\[
\{t\}\cup\{u_i:y_i=1\},
\]

with every other terminal separate. Their join connects \(s,t\) precisely when \(\bigvee_i x_i y_i=1\): a path can pass from Alice's block to Bob's block exactly at a shared bridge terminal.

For each bit string \(x\), the pair \((x,\overline{x})\) has answer zero. For distinct \(x,z\), at least one of the crossed pairs \((x,\overline z)\), \((z,\overline x)\) has answer one. A deterministic transcript determines a rectangle of possible input pairs. Two zero pairs cannot terminate at the same transcript, because the relevant crossed input would have the same transcript and Bob input as a zero pair but require answer one. This remains valid if only Bob outputs.

There must be at least \(2^m\) terminal transcripts, hence at least \(m\) communicated bits in the worst case. Sending Alice's \(m\) bits attains the bound for this one output. The lower bound allows arbitrary local recoding, local preprocessing, reader memory, interleaving and feedback. Input-dependent information already replicated across the boundary must be counted as prior communication or persistent data.

This is a checkable reason a long-distance native join cannot be made free simply by replacing pair marks with a convenient local notation. It concerns one native output across the cut, not the total communication to materialize every result predicate.

### The granted residual and tree result remains a baseline

For a fixed division, \(x\equiv x'\) when all outside completions give the same outside answers is exactly the coarsest sufficient one-way summary. On an already supplied tree it composes as described in the request; two sweeps can use these classes. Interaction can first obtain a relevant context instead.

None of that alone chooses the native predicates, rail grouping, new helper meanings, or generator-versus-predicate encoding. Those choices precede the placement of messages in this construction. Once the semantic design is derived, residual quotients or the previous affine compiler may optimize a compatible contact topology; their computation and routing costs still enter the ledger.

## 10. Source-level reader trace and invariance

Use \(14|25|3|6\) to denote the native partition with blocks \(\{1,4\},\{2,5\},\{3\},\{6\}\). The exported six-terminal trace is:

| Step | Native work | Available native pair facts or result |
|---|---|---|
| Load | \(A=14\mid25\mid3\mid6\), \(B=1\mid23\mid4\mid56\) | Complete input codes: \(14,25\) and \(23,56\) |
| Initialize join | Union the input facts | \(14,25,23,56\); all remaining positions are unresolved |
| First contact | \(25\land56\Rightarrow26\) | Establish that 2 and 6 belong to one output block |
| Second contact | \(25\land23\Rightarrow35\) | Establish that 3 and 5 belong to one output block |
| Third contact | \(26\land23\Rightarrow36\) | Establish that 3 and 6 belong to one output block |
| Complete | No rule can add a fact | \(14\mid2356\); all other pair propositions are now false |
| Continue with meet | Meet with \(123\mid456\) | \(1\mid23\mid4\mid56\), using coordinatewise AND |
| Continue with join | Join with \(16\mid2\mid34\mid5\) | Derive \(15\) from \(16,56\) and \(24\) from \(23,34\); obtain \(156\mid234\) |
| Later questions | Are 2 and 4 together? Are 1 and 4 together? What is 2's block? | Yes; no; \(\{2,3,4\}\), with the respective pair or row readings charged |

The native source generator first computes each displayed result independently. The emitted-rule interpreter then reconstructs it through the actual derived moves. The compiler never receives this explanatory trace as a circuit. Its optional operation requests supply only native operand identifiers and an operation name.

### Material changes

Changing the native law from divisor lcm to equivalence join changes the derived independent rails into pair predicates with binary transitivity contacts. The convex closure law forces wider contact or newly derived subset meanings. Changing the retained partition use from independent meet to independent join changes the actual predicate vocabulary from pairs to cuts. Permitting a generator list instead of independent meet changes the storage format and the subsequent decoding procedure. These are semantic and operational changes, not cosmetic changes of layout.

### Harmless redescription

Every source fixture has a copy with permuted native indices and entirely changed opaque labels. Its operation tables, requested operands and public tie order are transported by the same bijection. The audit maps the derived results back and checks identical native predicates, rule incidence, helper choices, canonical bases, and the reported numerical decisions.

The proof is direct: lattice equations, order, irreducibility, implication validity and exchange are preserved by native isomorphism. With a transported public order, deterministic tie decisions are preserved as well. If the public order itself is changed, a different minimum chain cover or canonical basis may be chosen; the feasible family and exact minima remain unchanged. The theorem does not claim a unique geometric orientation for a symmetric native subject.

## 11. Comparisons and limits

| Alternative or precedent | What it already provides | What this resolution adds or charges |
|---|---|---|
| Direct native table lookup | Given identified operands, the native answer is one table entry | Drawing construction is not faster than this oracle. It makes the required local reading/updating discipline executable and exposes its restrictions. Native identification and output formatting remain charged. |
| Direct symbolic gcd/lcm, partition algorithms, hull/span computation | Native algorithms can avoid enumerating the full lattice | Their arithmetic, connectivity, geometric or linear work is the fair baseline. This report proves organization and access properties, not a speed or perception advantage. |
| Recoding or duplicate data | A different code can make one operation independent; caches can accelerate later reads | Loading, synchronization, canonicalization, native decoding and persistence are explicit. The dual partition query proof shows an interaction can move to later reading. |
| Q119-style finite encoding/program search [7] | Complete bounded search after the instruction language and resource limits are fixed | Here the mandatory vocabulary is proved before search; contacts and helper candidate meanings come from the native law. Helper and query search are acknowledged finite searches, not presented as structural breakthroughs. |
| Q150 [1] | Forced lattice thresholds, minimum rails, closure correction, pair/cut partition counts | The closure correction is compiled into native interactions with a feedback-aware arity test, helper meanings, failure certificates, sustained traces and later-query costs. |
| Independent-mark engine [8] | Minimum separating binary coordinates compatible with every declared operation on its stated finite scope; other declared algebraic constructions | When independence fails, the current organizer derives cooperating native facts and additional predicates rather than merely rejecting the original code. The partition congruence proof also identifies a stronger independence obstruction. |
| Implicational-basis literature [2,3] | Closure organization, direct and ordered-direct bases, and implication minimization | These are substantial existing methods. We do not claim invention of lattice closure or implication derivation. The present optimization target is bounded simultaneous premises with feedback and fixed native meanings, plus physical and continuing-use costs. Minimum rule count, directness, minimum arity and minimum wiring are different objectives. |
| Matroid greedy methods [4] | A structural basis criterion and greedy optimization | Exchange is tested from the same opaque native tables, then used to offer a different code with its lost locality and canonicalization costs exposed. |
| Sufficient one-way summaries and distributed tree computation | Context-equivalence classes and their composition for a chosen decomposition | They do not themselves derive the mandatory predicates, added native meanings or code format. Their communication guarantees remain usable after those choices. |
| Communication/cell-probe methods [5,6,9] | Distinguish one-way information from interaction and relate query access to communication | Exact deterministic models and proofs are supplied here. A contact-arity bound is never promoted into an unrestricted communication bound. |
| Previous affine compiler [10] | Optimal directional message sizes on the specified tree and a criterion for independent binary recoding retaining XOR | No improvement to its established affine optimum is claimed. The new result derives the local meanings and contact incidence from different native combining laws, before a tree or sufficient messages is supplied. |

### Recognizing failure and deciding what additional information is needed

If the input fails the lattice identities, the structural organizer declines it with a native witness. This says that this method's premises fail, not that no useful drawing exists.

If the lattice passes but the contact budget fails, the fixed point and missing native fact identify the obstruction. Search may supply additional native thresholds; the designer may instead permit a wider contact, a carried accumulator, or another encoding. The simplex theorem proves the exact cost of two such repairs.

If exchange fails, the particular matroid greedy guarantee is unavailable; other generator searches remain possible. If the medium disallows the required routes or controller state, the layout or sequential interpreter is infeasible under that medium until those resources are supplied or the design is changed.

Without specified costs, no unique preferred point in the storage/contact/memory/distance/query tradeoff is forced. This is not used as an impossibility argument or as an excuse to leave the design open: the construction provides executable candidates, exact scoped optima, and their charged differences. Selecting a scalar objective or declaring one of the access contracts chooses among these candidates; arbitrary weighted wiring or unrestricted encoding optimization is not asserted.

## 12. Executable evidence and disposition

The programs are complete. The core organizer, native generators, transfer checks, independent audit and query planner use Python's standard library. The figure regeneration script additionally uses Matplotlib. The standalone HTML embeds its data and JavaScript and needs no network service.

From the extracted package directory:

~~~bash
python3 native_cases.py
python3 transfer_checks.py
python3 audit.py --output audit.json
python3 query_checks.py
python3 organizer.py --source native_sources/source_08.json --no-helpers --output simplex4-obstruction.json
python3 organizer.py --source native_sources/source_08.json --helper-limit 2 --output simplex4-repaired.json
~~~

The two last commands expose, respectively, the four-premise obstruction under a binary budget and its automatically derived two-helper repair.

The recorded transfer audit checks **274,500 native operation instances across 21 variants**, all ordered operand pairs for both operations, with no sampling and one unchanged organizer. It also checks all completed native codes and the supplied source-level histories. The separate audit checks INDEX, partition boundary and cut-query witnesses, simplex arity/helper witnesses, source renamings, and the canonical-basis caveat without importing the organizer.

The query audit checks **24 optimal adaptive plans and 324 native answers**. Its outputs include the full decision programs, preparation counts, control-state sizes, and traces. The reader independently passes **181,388 native executions** across its 12 designs and **5,736 alternate-rule-order executions**. Its embedded controls also pass a DOM harness for selection, stepping, completion and result reuse. Browser pixel/CSS rendering was not checked because no usable Chromium executable was available; the five static figures were rendered and inspected.

### Inspectable figures

![Derived native predicates, rails and fact activations](figures/01-derived-designs.png)

![A partition result used through successive native operations](figures/02-native-history.png)

![Wide contacts, derived helper predicates and carried reader memory](figures/03-helpers-and-memory.png)

![A changed continuing use changes the encoding and later query cost](figures/04-use-changes-design.png)

![Complete derived contact incidence for four-terminal partitions](figures/05-derived-routing.png)

The SVG versions provide scalable copies. The native indices, codes, incidence and route projections are also exported as JSON; none of these figures is the sole specification.

### Request closure

| Requested issue | Resolution |
|---|---|
| Derive local meanings without sufficient-message adapters | Theorem 1 forces native predicates from the selected independent operation; opaque-table transfer checks enforce the input separation. |
| Derive cooperation and intermediate availability | Theorem 2 derives incidence from native entailment; helper search derives persistent native meanings; the routed and sequential implementations place and obtain those values. |
| Preserve later uses | Complete-code invariant, canonical-basis restoration, source-level operation histories and explicit persistent-state contract. |
| Charge encoding, access, identifying marks and native recovery | Section 6 ledger, prepared tables, emitted addresses/routes and per-operation scan counts. |
| Distinguish eliminated from displaced interaction | Independent divisor operations versus cut-recoded partition joins and the exact later query lower bound. |
| Include interaction and feedback in bounds | Fixed-point dominance for native gates, first-activation helper bound, adaptive probe proof, interactive INDEX tradeoff and partition fooling-set bound. |
| Transfer with the second design withheld | One unchanged table-only compiler across divisor, partition, convex and subspace native laws; no subject switch in the organizer. |
| Compare strong existing results | Section 11 explicitly retains Q150, the independent engine, implicational bases, matroid methods, finite search, communication methods and the affine compiler as baselines. |
| Give figures, native traces, a consequential change and harmless redescription | Five generated figures, native histories, dual and helper variants, and transported-label/index/order audits. |
| Identify remaining designer choices | Native law and queries, retained locality, memory/contact/route model, persistence and costs; no supplied semantic circuit is required. |

The request is resolved under the declared finite-lattice/access criterion. No mathematical subclaim above relies on an unimplemented procedure or an unproved generalization beyond that criterion.

## References

1. Project Q150, [Deriving mark meanings and their arrangement](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q150.md). The chain-cover theorem is R. P. Dilworth, [A Decomposition Theorem for Partially Ordered Sets](https://mathweb.ucsd.edu/~asuk/dilworth.pdf), *Annals of Mathematics* 51 (1950), 161–166.
2. K. Adaricheva, J. B. Nation and R. Rand, [Ordered direct implicational basis of a finite closure system](https://rand.cs.uchicago.edu/files/dbasis.pdf), *Discrete Applied Mathematics* 161 (2013), DOI [10.1016/j.dam.2012.08.031](https://doi.org/10.1016/j.dam.2012.08.031).
3. K. Bertet and B. Monjardet, [The multiple facets of the canonical direct unit implicational basis](https://www.sciencedirect.com/science/article/pii/S0304397510000034), DOI [10.1016/j.tcs.2009.12.021](https://doi.org/10.1016/j.tcs.2009.12.021). See also J.-L. Guigues and V. Duquenne, [Familles minimales d'implications informatives résultant d'un tableau de données binaires](https://www.numdam.org/item/MSH_1986__95__5_0/), *Mathématiques et sciences humaines* 95 (1986), 5–18.
4. J. Edmonds, [Matroids and the greedy algorithm](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Edmonds1971.pdf), *Mathematical Programming* 1 (1971), 127–136, DOI [10.1007/BF01584082](https://doi.org/10.1007/BF01584082).
5. T. Roughgarden, [Lecture 2: Lower Bounds for One-Way Communication](https://theory.stanford.edu/~tim/w15/l/l2.pdf), Stanford CS369E, 2015.
6. P. B. Miltersen, N. Nisan, S. Safra and A. Wigderson, [On Data Structures and Asymmetric Communication Complexity](https://www.brics.dk/RS/94/41/BRICS-RS-94-41.pdf), BRICS RS-94-41, 1994; later *Journal of Computer and System Sciences* 57 (1998), 37–49.
7. Project [Q119](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q119.md), finite search under a bounded display instruction language; and [Q138](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/f96901735b74d88e5c4f4ca6167786ce4e435152/archive/docs/research/addressed/Q138.md), regional context equivalence and decomposition.
8. Project [Independent marks and their interpretations](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/e466b5a/tools/engines/reader_operations), pinned engine documentation and native-operation checking contract.
9. T. Roughgarden, [Lecture 4: Boot Camp on Communication Complexity](https://theory.stanford.edu/~tim/w15/l/l4.pdf), Stanford CS369E, 2015. The deterministic rectangle/fooling-set method is used with the explicit native reduction in Section 9.
10. Project [Previous Q162 affine compiler and proof package](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/docs/research/responses/pending/Q162-resolution.zip), the baseline explicitly granted in the new request.
