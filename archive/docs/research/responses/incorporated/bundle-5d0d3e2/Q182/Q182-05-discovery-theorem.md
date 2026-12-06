# Q182 round 05 — Discovery theorem for the fixed finite grammar

This appendix proves the guarantees of `Q182-05-procedure.md`, whose frozen SHA-256 is:

    09f69f25c3c307240e1304bac1b4d63dc91c82cc95b097fe268c531d25e8691e

The theorem concerns the declared native range and the declared figure operations. It does not assume that the input has a decomposition, a compatible family of separately chosen witnesses, or a short proof in a preferred native theorem calculus.

## 1. Native sentence and exact semantics

Let the native sentence be

\[
Q_1x_1\cdots Q_nx_n\;\bigwedge_{a=1}^{k}A_a,
\tag{1}
\]

where each $Q_i$ is $\forall$ or $\exists$, each domain $D_i$ is a finite nonempty explicitly enumerated set, and every $A_a$ is an explicitly supplied relation on a listed subset $S_a$ of the bound variables. An atom's positive tuples are exhaustive. A tuple not listed is false. Nullary relations are either $\{()\}$ or $\varnothing$. The conjunction with no atoms is true.

Equality of values is typed equality. An integer and a string spelling that integer are distinct values. A variable name identifies one binding across every atom mentioning that variable. Different variable names identify different bindings, even when their selected values are equal.

A positive strategy chooses each existential value using only previously selected values in the native prefix. A negative counterstrategy chooses each universal value using only previously selected values. Its correctness requires a false terminal conjunction for every sequence of existential opponent choices. These are the ordinary finite perfect-information semantics of (1).

The executable promise has $n\le4$, $k\le5$, and $1\le|D_i|\le3$. Recognition checks finite syntax and typing, not the truth of (1) or the existence of a preferred proof device.

## 2. Canonical state meanings

A state is $(\alpha,e,P)$. The assignment $\alpha$ fixes the first $\ell$ native variables. The integer $e$ specifies the last $e$ variables already eliminated. Require $\ell+e\le n$. The partition $P$ divides the source-atom identifiers into current bags. For $k=0$, the partition is empty.

Write

\[
L=\{x_{\ell+1},\ldots,x_{n-e}\},\qquad
E=\{x_{n-e+1},\ldots,x_n\}.
\]

For each eliminated variable $x\in E$, all atoms whose original scopes mention $x$ must lie in one current bag, unless no atom mentions $x$. This is a provenance condition, not a claim that separate existential answers happen to agree.

For bag $B\in P$, its live scope is

\[
S_B=\left(\bigcup_{a\in B}S_a\right)\cap L.
\]

Its canonical relation $F_B$ consists of the assignments $s$ on $S_B$ for which

\[
Q_{n-e+1}x_{n-e+1}\cdots Q_nx_n\;
\bigwedge_{a\in B}A_a
\tag{2}
\]

is true after substituting $\alpha$ and $s$. Variables in the displayed suffix but absent from this bag leave its truth unchanged because their domains are nonempty. Relation columns may be arranged in any stated order, but the column-to-native-variable map is retained.

The state sentence is

\[
Q_{\ell+1}x_{\ell+1}\cdots Q_{n-e}x_{n-e}
\;\bigwedge_{B\in P}F_B.
\tag{3}
\]

### Quantifier extraction lemma

If $x$ is absent from $G$ and $D_x$ is nonempty, then for either quantifier $Q$,

\[
Qx\;(F(x)\land G)\quad\Longleftrightarrow\quad (Qx\;F(x))\land G.
\tag{4}
\]

For $G$ true, both sides reduce to $QxF(x)$. For $G$ false, both sides are false: the left has a constant-false body on a nonempty domain. This proves both cases directly. If the domain were empty, the universal case with $G$ false would fail; the nonempty-domain assumption is substantive.

### State invariant

At every valid reachable state, (3) is equivalent to the original sentence after fixing its outer prefix to $\alpha$.

Proof: start with singleton bags and $e=0$, where the statement is the original conjunction. For the eliminated suffix, the provenance condition ensures that each eliminated variable affects at most one bag. Repeated application of (4), in the original suffix order, moves that variable's quantifier into its one relevant bag. The result is exactly the conjunction of canonical relations (2). This also proves that canonical factor meanings depend on the state, not on which valid sequence of earlier merges and eliminations reached it.

## 3. Soundness of every allowed operation

### JOIN and PRODUCT

Merge distinct bags $B,C$ and replace their factors by the natural join

\[
F_{B\cup C}=F_B\Join F_C.
\tag{5}
\]

An assignment $s$ belongs to this join exactly when its restrictions belong to both child relations. All common live coordinates have the same value because they are restrictions of that one assignment. This is not the weaker condition that each factor separately has some row.

Equation (5) agrees with the canonical bag definition. Every already eliminated variable has its complete atom support in one of the two bags or outside both. Applying (4) therefore distributes the eliminated suffix over their conjunction without splitting a binding. Merging cannot invalidate the provenance condition.

If $S_B\cap S_C=\varnothing$, compatible row pairs are all pairs and the join is a Cartesian product. The PRODUCT label is determined by this exact empty interface, not supplied by the native author. A joint row restricts uniquely to its two child rows, so the two row-reference connectors per joined row are sufficient.

### Inner EXISTS and FORALL

Let $x=x_{n-e}$ be the next innermost remaining variable. Elimination is permitted only if all current factors mentioning $x$ have been merged into one factor $F_B$. By (4), the quantifier may pass every unrelated factor.

For $Q_x=\exists$, the output is

\[
G(s)\quad\Longleftrightarrow\quad
\exists v\in D_x\;F_B(s,x=v).
\tag{6}
\]

For $Q_x=\forall$, the output is

\[
G(s)\quad\Longleftrightarrow\quad
\forall v\in D_x\;F_B(s,x=v).
\tag{7}
\]

The suffix eliminated in (2) is extended by exactly this quantifier, in its original order. Thus both operations preserve the state invariant. EXISTS retains supporting values for reconstruction. FORALL tests every value against the same surviving tuple $s$. Choosing a different value of a surviving outer coordinate in each column would violate (7).

If no factor mentions $x$, its quantifier is vacuous and may be removed by nonemptiness. A player-controlled irrelevant value can be chosen as the first declared domain value. An opponent-controlled irrelevant value is accepted and ignored; it is not silently replaced by that default.

### Outer CASE

Let $x=x_{\ell+1}$ be the next outermost remaining variable. For every $v\in D_x$, restrict every current factor by the same native substitution $x=v$. Restriction commutes with the eliminated inner suffix because $x$ is not one of its quantified variables. The resulting factors therefore have the canonical meanings for $(\alpha[x=v],e,P)$.

The current truth is the conjunction of branch truths for $\forall x$ and their disjunction for $\exists x$. Therefore a positive universal or negative existential certificate requires every branch. A positive existential or negative universal certificate requires one decisive branch, with its value retained. A restricted observation or reordered quantifier cannot be substituted here: CASE always uses the next native outer variable.

### Terminal states

When no variables remain, every factor is nullary. Natural join is Boolean conjunction. After the required merges, the empty tuple is present exactly when the sentence is true. With no atoms, the conjunction is true and the nonempty-domain quantifiers are handled by VACUOUS.

These arguments prove local soundness for every move. They also explain the physical relationship each rule must display: common-coordinate equality, independent tuple concatenation, a full domain-value grouping, or an exhaustive/decisive case split with its quantifier.

## 4. Termination and the 9,308-state bound

At state $(\alpha,e,P)$ define

\[
\rho=|\alpha|+e+(k-|P|).
\]

Each merge increases $k-|P|$ by one. Each inner elimination increases $e$ by one. Every outer case child increases $|\alpha|$ by one. Hence every recursive edge strictly increases $\rho$. For $k>0$, its maximum is $n+k-1$; for $k=0$ the maximum is $n$. There is no cycle in the recurrence.

For an outer prefix length $\ell$, there are at most $3^\ell$ assignments and $n-\ell+1$ choices of $e$. There are at most $\operatorname{Bell}(k)$ atom partitions. Thus the number of abstract states is at most

\[
\operatorname{Bell}(k)
\sum_{\ell=0}^{n}(n-\ell+1)3^\ell.
\]

At the declared bounds this is

\[
52(5+12+27+54+81)=52\cdot179=9{,}308.
\tag{8}
\]

Invalid provenance states are excluded, so this is an upper bound. Each state has at most $\binom52=10$ merge choices, one next-inner elimination choice and one next-outer case choice. A case examines at most three child states. These counts bound planner states and transitions; native relation calculation and literal-value encoding still have their own finite costs.

## 5. Complete fallback and the 8,377-record output bound

From any valid state, merging all remaining bags preserves validity. Once there is one bag, every remaining variable's support is in that bag or empty. All remaining variables may therefore be eliminated from the inside outward. The process reaches a terminal truth value. With no bags, all remaining variables are vacuous. Thus at least one complete plan exists at every recognized input, independently of which compact plan the optimizer selects.

The fallback proves or refutes the complete sentence. It does not assume the answer, and its leaves are the original atomic relations. Its computed tables retain their generating joins and quantifier operations, so no global truth or witness table is introduced as an unexplained native leaf.

The declared tariff is

\[
T(F)=(|S_F|+1)\max(1,|F|).
\]

For a relation on at most four coordinates of size at most three, $|F|\le81$ and $T(F)\le405$. The native leaf charge is therefore at most $5\cdot405=2{,}025$.

A merge has charge

\[
1+T(F)+T(G)+T(J)+2|J|+|S_F\cap S_G|,
\]

which is at most $1+3\cdot405+162+4=1{,}382$. At most four fallback merges contribute at most $5{,}528$.

When at most $r$ variables remain, one nonvacuous inner elimination has charge at most

\[
1+(r+1)3^r+r3^{r-1}+3^r+3
=4+(r+2)3^r+r3^{r-1}.
\]

For $r=4,3,2,1$, these are $598,166,46,14$, summing to $824$. A vacuous elimination costs at most four and is no larger than the corresponding bound. Consequently the complete fallback root cost is at most

\[
2{,}025+5{,}528+824=8{,}377.
\tag{9}
\]

Zero-atom and zero-variable cases are cheaper. Therefore every recognized input has a complete selected certificate no more expensive than this fallback under the fixed objective.

The bound is attained by this particular fallback: take four ternary variables and five distinct atom identifiers, each naming the full $81$-tuple relation on all four variables. Every fallback merge has the maximal common scope and full output relation; successive eliminations have the four displayed maximal charges. This proves sharpness for the fixed full-join fallback tariff, not for the optimized certificate cost.

This is a bound on charged inspection records, not file bytes, pixels, reader time or the length of arbitrary integer/string labels. The native interpretation, rule teaching and literal encodings are additional disclosed costs. Long value names must remain recoverable through full labels or exact references; truncation cannot identify distinct native values.

## 6. Minimum-cost selection is an actual discovery procedure

Let $C(s)$ be the least additional certificate cost from a state $s$, excluding the native leaves already charged once at the root. For every allowed operation, its local charge is determined by the state's exact factors and its selected rule, not by the implementation history.

For a merge, inner elimination or VACUOUS move, the candidate cost is its local charge plus $C(s')$. For CASE, add its header/domain charge and the restricted-factor display charge plus continuation cost for every retained branch. Required-all branches are summed. A decisive existential-positive or universal-negative case selects the least-cost decisive branch, including that branch's display charge.

Induction downward from maximal $\rho$ proves the recurrence returns $C(s)$. Every legal plan begins with one of the enumerated moves. Its children cannot be cheaper than their recurrence minima, and choosing those minima constructs an allowed plan attaining the candidate value. Taking the least candidate therefore gives exactly the least cost in the grammar.

The second criterion, the number of operation nodes, is additive and obeys the same argument among equal-cost plans. Canonical serialization supplies a deterministic final choice among the remaining finite set. Memoization saves computation, but repeated branches still contribute repeated display charges; computational reuse is not mistaken for free printed panels.

The planner thus selects product versus common-interface join, elimination order, inside-out evaluation versus outer case organization, and decisive versus exhaustive branches. It does not receive a native-theorem recognizer, a chosen proof mechanism, or a per-example device hint. Its completeness is relative to the fixed operations, but the native success range is specified independently of which of those operations wins the search.

## 7. Positive strategy and negative counterstrategy readback

The proof can be strengthened to a constructive invariant: for every live tuple in a factor, its derivation recovers a winning strategy for the already eliminated suffix restricted to that bag; for every absent live tuple, it recovers a counterstrategy for that restricted suffix. The factor's source provenance identifies the native atoms to be checked at the leaves.

At a native leaf there are no eliminated choices. Present or absent membership is the supplied atomic fact.

At a positive JOIN, restrict the common live tuple to both children and combine their positive suffix strategies. Already eliminated variables have complete source support in one child, so no eliminated binding is assigned independently by both children. Their original quantifier order is retained; a child strategy may ignore earlier moves relevant only to the other child. At a negative JOIN, at least one child restriction is absent. Choose such a child and use its counterstrategy. Its failed native atom makes the whole conjunction false, regardless of choices relevant only to other bags.

At an EXISTS card, a surviving tuple has at least one supporting eliminated value. Choose a retained support using the live tuple, whose variables all precede the eliminated variable in the native prefix. Do not inspect future universal moves. For an absent tuple, every value fails; the counterstrategy observes the opponent's existential value and follows that value's failed continuation.

At a FORALL card, a surviving tuple supports every eliminated value. Observe the opponent's actual universal value and follow the corresponding continuation while keeping the same outer live tuple. For an absent tuple, choose a failing universal value and its counterstrategy. That choice uses only values already available in the prefix.

CASE readback is the direct dual: positive $\forall$ follows the actual input branch, positive $\exists$ selects the displayed successful value, negative $\forall$ selects the displayed failing value, and negative $\exists$ retains and responds to every possible opponent branch. VACUOUS player choices use the declared default; opponent choices are accepted and ignored.

These rules prove readback for arbitrary mixtures of outer cases and inner eliminations. An inner table is computed before the reader receives all future moves, but its selected support is a function of the earlier live tuple only. Semantic preprocessing does not grant an existential access to a later universal value.

At the root, positive readback gives a native witness strategy satisfying every original atom on every universal play. Negative readback gives a native counterstrategy and a false original atom on every existential play. A complete finite checker can independently enumerate all opponent choices and verify those statements without trusting the planner's search trace.

## 8. Why local diagram readback is a proof rather than a verdict display

The selected artifact must expose the inputs and local operation of every derived table. A JOIN card displays the exact common-key alignment and every compatible joined row. PRODUCT displays disjoint coordinate sets and tuple concatenation. EXISTS and FORALL display the full declared domain-value grid against each surviving-coordinate assignment. CASE displays its quantifier, full finite domain and every logically required branch. Native atoms remain the only source facts.

A reviewer can therefore check each step by finite table inspection and named-coordinate equality, then recover the root strategy or counterstrategy by the rules above. The search alternatives and the producer's derivation of the optimizer are unnecessary for this checking. Merely printing the final empty/nonempty relation would remove this local proof contract and is not the construction established by this theorem.

## 9. Observation-release repair

The fixed repair class preserves domains, atoms, the order among universal variables, and the order among existential variables. It allows a universal observation to move before an existential choice: equivalently, candidate orders are reachable by adjacent exchanges $\exists x\,\forall u\mapsto\forall u\,\exists x$. A pair already ordered observation-before-choice cannot be reversed in the other direction. There are finitely many such interleavings. Charge a candidate by the number of existential/universal pairs whose order changes from choice-before-observation to observation-before-choice.

Run the same complete recurrence on every candidate. A true candidate of least charge supplies a checked repaired information contract and a diagram for it. Exhaustion proves minimality within this declared repair class. It does not prove that no other change of hypotheses or reader interaction could work.

Moving a universal observation earlier cannot destroy an existing positive strategy: the existential player may ignore the additional information and use the former strategy. Therefore the order with every universal before every existential is the most permissive candidate. If it remains false, observation release alone cannot repair the sentence. Its counterstrategy is a mathematical obstruction in the stated class of repairs, not evidence that the planner merely failed to find a convenient proof.

## 10. Decision for the general design goal

For the prospectively recognized finite range, the theory discharges native truth/refutation, preservation of dependencies, complete case coverage, construction and selection of a proof plan, local diagram semantics, witness/counterstrategy recovery, and minimal cost in the declared grammar. It also decides the specified observation-release repair problem.

It does not claim a best human-readable picture, a short certificate for every input, arbitrary observation architectures outside the prefix contract, or coverage of infinite families from finite samples. Failure of a native sentence, failure under an information restriction, failure of a chosen repair class, an unsupported native input, and a renderer/resource limit are different outcomes and must remain differently labelled.

The two independent applications test whether the fixed procedure actually selects materially different relationships. The theorem itself does not depend on their success: the finite state bound, complete fallback, exact recurrence and constructive readback cover every recognized sentence before its selected proof form is known.
