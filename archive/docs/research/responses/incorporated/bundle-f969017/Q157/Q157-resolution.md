# Q157 · Deriving consequential uses from a subject

## Disposition

The request is resolved by a constructive theorem on explicit effective classes, with a precise boundary on what the source determines.

**A subject can generate a consequential menu without a supplied query or workload.** One must declare a principle for generating uses and a model of display access. The construction below derives every irredundant enabling certificate and every inclusion-minimal blocking deletion, for every native assertion. It then computes every maximal jointly realizable bundle of those capabilities, supplies a figure for each bundle, and identifies every minimal combination that the specified device cannot realize. No preference score, selected target, expected answer, or design menu is input.

The principle does not predict a person's interests. It makes a particular class of interests available for inspection. Its coverage is exact for that class, not for all possible uses of mathematics. A different principle on the same subject can produce a different correct menu; §10 proves this ambiguity explicitly.

The complete implementation is [q157.py](q157.py). The [interactive demonstration](Q157-demo.html) recomputes capabilities and layouts from editable native inputs. The [check results](Q157-checks.json) record the independent semantic and finite-layout checks. All statements below are proved; finite tests validate the implementations, not the unbounded theorems.

## 1. Input, access, and the choices made by the construction

### 1.1 Semantic input

Let $E$ be a finite set of named native assertions. Let $\Omega$ be a stated class of valuations, with a satisfaction relation $\omega\models e$. Write

\[
A\models e
\quad\Longleftrightarrow\quad
\forall\omega\in\Omega\;[(\forall a\in A,\ \omega\models a)\Rightarrow\omega\models e].
\]

For a general truth table, an inconsistent premise set can entail a target vacuously. The generic policy therefore concerns logical entailment. Operational recovery is claimed only for the graph and vector interpretations proved below; their homogeneous assertions have a common satisfying valuation.

The required effective contract is: decide this relation for every $A\subseteq E$, and give checkable positive evidence or a countervaluation as appropriate. A finite satisfaction table meets the contract directly. The graph and vector adapters in §4 meet it without enumerating their valuation classes.

Thus the input may be laws with explicit finite semantics, a native finite graph, a finite indexed vector configuration over an effective field, or another explicitly interpreted source with decidable entailment. This is not a procedure for interpreting arbitrary prose or deciding an arbitrary infinite theory. A procedure that always generated all the certificates below would, in particular, decide entailment. We require that capability explicitly.

Define

\[
\operatorname{cl}(A)=\{e\in E:A\models e\}.
\]

This is a closure operator. Extensivity follows because every valuation satisfying $A$ satisfies each member of $A$. Monotonicity follows because adding premises restricts the valuations under consideration. For idempotence, $A$ and $\operatorname{cl}(A)$ have exactly the same satisfying valuations, so they have the same consequences.

### 1.2 Added assumptions

| Choice | What it commits us to |
|---|---|
| Semantic adapter | Which native facts count as premises and conclusions, and what their truth means. Graph incidence becomes equality constraints; vectors become homogeneous linear constraints. |
| Candidate principle | Preserve **all inclusion-minimal positive and negative certificates**, for all targets. This privileges sufficient explanations and loss of sufficiency. |
| Universal access promise | Every certificate of a chosen capability must be accessible. Finding one preferred certificate is a different promise. |
| Reader and device | A fixed line, one selectable token per native assertion, and exact selection by a bounded number of intervals. |
| Evidence access | Native endpoints or vector coordinates remain readable; positive witnesses, countervaluations, and minimality checks can be inspected. Their construction and reading are charged. |
| Selection among designs | Return every maximal feasible capability bundle. No interest ranking is inferred. A label-based tie-break chooses one witness layout for a bundle. |

The semantic adapter is real work, not a cost-free inference from a domain name. The same generator receives only entailment answers; it does not branch on whether the source is a graph or a matrix. In particular, neither “find paths” nor “find linear recoveries” is supplied as an intended task. Their meanings are consequences of the adapters and the certificate theorem.

### 1.3 The device

For $n=|E|$, a line display is a bijection between $E$ and $n$ ordered, distinguishable slots. A gesture selects every token from one endpoint slot through another, inclusive. It cannot skip an intervening token. Let $L_{n,k}$ allow the union of at most $k$ such interval selections. The base promise is $k=1$.

The layout remains fixed throughout the exercise of a capability bundle. Tokens are not repeated; the result of selecting a token is its native identifier. There is no hidden predicate filter, automatic selection of a computed answer, rearrangement between requests, or special decoder that turns an arbitrary selected code into an arbitrary native set. Reading a token's native data and selecting the token are distinct operations.

If minimum slot width is $w$ and available width is $W$, the figure requires $nw\le W$. The growing-family theorems permit growing space. They make no claim that arbitrarily many distinguishable tokens fit a fixed-resolution screen. Pagination, duplication, and alternative gestures are explicit device changes.

## 2. The common mathematical step: positive and negative certificates

For each $e\in E$, let $U_e=E\setminus\{e\}$. Compute

\[
H_e=\min_{\subseteq}\{A\subseteq U_e:e\in\operatorname{cl}(A)\},
\qquad
K_e=\min_{\subseteq}\{D\subseteq U_e:e\notin\operatorname{cl}(U_e\setminus D)\}.
\tag{1}
\]

Here “minimal” always means inclusion-minimal, not minimum cardinality. The target itself is excluded from both sets, so $\{e\}$ cannot serve as its own alternative explanation.

The two resulting capabilities are:

- $W_e$: select **any** irredundant sufficient premise set $A\in H_e$, and inspect its native evidence for $e$.
- $B_e$: select **any** inclusion-minimal deletion $D\in K_e$, and inspect why the remaining premises fail to force $e$, including evidence that restoring any one deleted premise restores sufficiency.

The promise in each case quantifies over **every** member of the family. The person may choose which one to exercise. A demonstration of one member is an example of the capability, not its full specification.

### Theorem 1 — exact generation and duality

For every finite semantic input satisfying §1.1, (1) is computable, and

\[
K_e=\min_{\subseteq}\{D\subseteq U_e:\forall A\in H_e,\ D\cap A\ne\varnothing\}.
\tag{2}
\]

Moreover, every sufficient alternative premise set extends some member of $H_e$, and every deletion that destroys sufficiency extends some member of $K_e$.

**Proof.** Enumerate all subsets of $U_e$, test the semantic condition in (1), and keep its inclusion-minimal satisfying subsets. The positive predicate is monotone in $A$; the negative predicate is monotone in $D$. For either predicate, a satisfying set is minimal exactly when deleting any single member makes the predicate false. If some proper subset satisfied it, a single-member deletion lying above that subset would also satisfy it.

For $S\subseteq U_e$, finiteness gives

\[
e\in\operatorname{cl}(S)
\iff\exists A\in H_e\;(A\subseteq S).
\]

Putting $S=U_e\setminus D$, negation says precisely that $D$ meets every member of $H_e$. Taking minimal such $D$ proves (2). Repeated deletion from any satisfying finite set gives a minimal one, proving the last assertion. ∎

This is the actual generating step. The targets are all native assertions; the outputs and their numbers depend on the source laws. The dualization generates a second kind of activity—destroying all explanations—from the first kind. It is not a supplied second command.

### Empty cases

If $H_e=\varnothing$, there is no alternative explanation and $K_e=\{\varnothing\}$: sufficiency is already absent. If $H_e=\{\varnothing\}$, the target follows without premises and $K_e=\varnothing$: deleting other premises cannot prevent it. The implementation reports these as status facts. It does not advertise vacuously satisfied universal conditions as usable recovery capabilities. All native assertions remain displayed.

## 3. Which generated differences matter to a display decision?

Let $\mathcal C$ be the generated nontrivial capabilities. For a permitted display $d$, write $d\Vdash c$ when it realizes every required selection of $c$. Define

\[
F(c)=\{d:d\Vdash c\},\qquad
F(S)=\bigcap_{c\in S}F(c).
\tag{3}
\]

This gives the decision criterion.

- Two native meanings are **equivalent for this display decision** exactly when their $F(c)$ sets agree. Preserve both meanings, but do not ask the reader to resolve a geometrical difference that does not exist.
- Given already-required capabilities $T$, choosing $c$ rather than $d$ changes the permitted layouts exactly when $F(T\cup\{c\})\ne F(T\cup\{d\})$.
- A forced two-way choice requires both alternatives individually feasible and their intersection empty. Merely having different outputs does not establish a tradeoff.
- If the intersection is nonempty, supply a combined witness. If an individual feasible set is empty, say which device promise must change before that activity is available.

Pairwise tests are insufficient. The construction returns every inclusion-maximal feasible bundle and every inclusion-minimal infeasible bundle. For the cycle family in §6, every two positive capabilities fit but every three fail.

### Theorem 2 — complete finite synthesis on the line

For an order $\pi$, let $r_\pi(A)$ be the number of maximal consecutive runs of selected positions. Then

\[
\pi\Vdash_{L_{n,k}} c
\iff\forall A\in\mathcal R_c,\ r_\pi(A)\le k,
\tag{4}
\]

where $\mathcal R_{W_e}=H_e$ and $\mathcal R_{B_e}=K_e$. Enumerating all $n!$ orders and applying (4) computes the complete feasible-bundle set. Every feasible bundle is a subset of one returned maximal bundle. Every infeasible bundle extends a returned minimal obstruction.

**Proof.** A union of $k$ intervals has at most $k$ selected runs. Conversely, each selected run is one interval, so at most $k$ runs give an executable selection. Every permitted layout induces one enumerated order; spacing and token style cannot change its selected runs. The family of feasible bundles is downward closed. In a finite downward-closed family, every member extends to a maximal member, and every excluded member extends a minimal excluded member. ∎

The single-interval test is the consecutive-ones problem: make one incidence row for each required native subset and permute the columns. Booth and Lueker give a linear-time recognition method for a **supplied** incidence matrix [4]. That improves one feasibility test; it neither generates the capabilities nor removes the possible exponential size of all their certificates or all their alternative bundles. The executable deliberately uses transparent permutation enumeration.

## 4. Native meanings in two independently specified input classes

### 4.1 Every finite simple graph

Input is a finite loopless simple graph $G=(V,E)$, given by endpoint records. For each edge $uv$, use the assertion $x_u=x_v$, with valuations $x:V\to\{0,1\}$.

Then

\[
A\models uv
\iff u\text{ and }v\text{ are connected by edges from }A.
\tag{5}
\]

A path forces equality transitively. Conversely, if the endpoints are disconnected, assign $0$ to vertices reachable from $u$ and $1$ to the others. Every edge in $A$ has equally colored endpoints, while $uv$ does not. This proves $5$ and supplies a native countervaluation.

Consequently, $H_{uv}$ is exactly the family of simple alternative paths from $u$ to $v$ in $G-uv$. Any connecting edge set has a simple path; minimality says that no other edge is retained. $K_{uv}$ is exactly the family of inclusion-minimal edge deletions disconnecting those endpoints in $G-uv$, by Theorem 1.

Thus the two generated activities are: select an alternative path, or select a minimal set of edge losses that destroys every alternative path. A positive certificate prints the ordered vertices and edges. A negative certificate prints a separating coloring, and a path after restoring each selected edge. These are statements about the original graph, not about an arbitrary quotient of its labels.

### 4.2 Every finite indexed vector configuration

Input is an indexed family $(v_e)_{e\in E}$ in a finite-dimensional vector space over a field with effective exact arithmetic. The implementation supports the rationals and prime finite fields. Distinct identifiers denote distinct entries of the family; entries are permitted to denote equal vectors. The indexed-family distinction is explicit and is not an injective encoding claim.

Take valuations to be linear functionals $\phi\in V^*$, and let $e$ assert $\phi(v_e)=0$. Then

\[
A\models e
\iff v_e\in\operatorname{span}\{v_a:a\in A\}.
\tag{6}
\]

A linear combination proves the forward implication from span membership to entailment. If $v_e$ lies outside the span, extend a basis of that span first by $v_e$ and then to the ambient space. The linear functional that is $0$ on the retained basis and $1$ on $v_e$ is a countervaluation. No chosen inner product is needed; coordinates merely write a functional as a row of coefficients.

A nonempty minimal support $A$ is linearly independent, and its unique expression

\[
v_e=\sum_{a\in A}\lambda_a v_a
\tag{7}
\]

has every coefficient nonzero. A dependence among $A$, or a zero coefficient, would permit a premise to be removed. Conversely, independence and nonzero coefficients prove minimality.

Equation (7) gives more than homogeneous entailment: for **every fresh linear measurement functional** $\phi$,

\[
\phi(v_e)=\sum_{a\in A}\lambda_a\phi(v_a).
\]

Thus $W_e$ means recover a missing measurement from any irredundant alternative measurement set. $B_e$ means discard any inclusion-minimal set of other measurements that makes the target unrecoverable. Its counterfunctional and the zero functional agree on every retained measurement but disagree on the target. Restoring any deleted measurement supplies a recovery formula.

These adapters operate on all inputs in their stated classes. Their correctness does not depend on the examples below, and the common certificate and layout engines do not inspect a domain name.

## 5. The supplied four-state control

Let command $A$ have orbits $01,23$, and $B$ have orbits $02,13$, where (01) means the set $\{0,1\}$, not an ordered word.

The order $0,1,2,3$ supports every $A$-orbit. The order $0,2,1,3$ supports every $B$-orbit. Joint support would require the four distinct pairs $01,23,02,13$ to be adjacent. A four-slot line has exactly three adjacent pairs, so joint support is impossible in $L_{4,1}$.

This excludes every fixed single-token-per-state line with the stated direct interval access. It excludes neither arbitrary encodings nor other gestures or geometries.

The square

\[
\begin{matrix}0&1\\2&3\end{matrix}
\]

supports $A$ by row selection and $B$ by column selection. If $B=A$, their feasible sets agree and the first line supports both. The relabelling $1\leftrightarrow2$ exchanges the two original commands and transports their witness layouts; it does not select a preferred command.

![The control: individual lines and the common square](Q157-control.png)

The demonstration therefore asks a consequential question only after showing both actions: “With a fixed one-interval line, which orbit activity must be supported? If both matter, is row/column access or two interval selections permitted?” Under duplicated commands there is no such choice. If the person insists on both original activities and on the exact base device, clarify the inconsistent promises. Do not ask them to choose between identities that already fit in two bits.

## 6. A growing graph family: higher-order conflicts

Consider the independently specified cycle graph $C_n$, $n\ge3$, with edge set $E$. The generator derives

\[
H_e=\{E\setminus\{e\}\},\qquad
K_e=\{\{f\}:f\ne e\}.
\tag{8}
\]

There is exactly one simple detour after removing $e$: all the other edges. Losing any one of those edges destroys that detour, and no deletion smaller than a singleton does so.

In a line, $E\setminus\{e\}$ is an interval exactly when $e$ occupies an endpoint. Therefore every negative capability $B_e$ fits every line, while at most two different $W_e$ capabilities fit. Any specified two do fit: put their targets at the two endpoints.

**The exact maximal bundles are**

\[
\{B_e:e\in E\}\ \cup\ \{W_i,W_j\},\qquad i\ne j.
\tag{9}
\]

Every triple of distinct positive capabilities is a minimal infeasible bundle. This differs from the control: testing every pair would miss the entire obstruction.

For a five-cycle ordered $a,b,c,d,e$, detours for $a$ and $e$ are the suffix $bcde$ and prefix $abcd$. The detour for $c$ is $abde$, requiring two intervals. To support $a,c$ instead, use $a,b,d,e,c$. None of these layouts drops the remaining edge identities or the single-edge loss tests.

A two-interval line supports all the capabilities in (8), in any order: a complement of one slot has at most two runs. A circular arrangement with one contiguous circular-arc gesture also supports every detour: traverse all but the target slot. This is a verified combined alternative, not an impossibility for all figures.

## 7. A different growing family: rank-two measurements

For $n\ge4$, take rational vectors

\[
q_i=(1,i),\qquad i=0,\ldots,n-1.
\]

Any two are independent; no one spans a different one. Hence the same generator derives

\[
H_e=\binom{E\setminus\{e\}}2,\qquad
K_e=\binom{E\setminus\{e\}}{n-2}.
\tag{10}
\]

A native positive witness for $i,j\ne e$, $i\ne j$, is

\[
q_e=\frac{j-e}{j-i}q_i+\frac{e-i}{j-i}q_j.
\tag{11}
\]

For the blocker $D=E\setminus\{e,j\}$, only $q_j$ remains available. The functional $\phi_j(x,y)=y-jx$ is zero on $q_j$, nonzero on $q_e$, and becomes insufficient as a counterexample as soon as any other vector is restored. This verifies both blocking and minimality.

### Exact display consequences

Every individual $W_e$ is impossible in a one-interval line: it requires every pair among at least three other tokens to be adjacent, including a triangle of pair requirements. Every individual $B_e$ is also impossible. Delete the target's column from a proposed order; each complement of one element in the remaining $n-1\ge3$ elements would have to be an interval. That would require every remaining element to be an endpoint.

The correct response is not to choose a misleadingly “best” one-interval layout. The promised capabilities need broader access or an explicit restriction on which certificates must remain available.

There is an exact alternative. Across all targets, the required sets are all two-element subsets and all $(n-2)$-element subsets. For a subset of size $s$ in an $n$-slot order, the maximum possible number of selected runs is

\[
\min(s,n-s+1).
\tag{12}
\]

There are at most $s$ runs, and each pair of successive runs needs an unselected separator, giving at most $n-s+1$. Alternating selected and unselected positions until one kind is exhausted attains the bound.

Therefore the exact interval budget for all positive and negative capabilities is

\[
k^*(n)=\min(3,n-2)=
\begin{cases}2&n=4,\\3&n\ge5.\end{cases}
\tag{13}
\]

The upper bound holds in every order: a pair has at most two runs, and omitting two slots leaves at most three. For $n\ge5$, omit slots 2 and 4. The selected slots have three runs, and this set is a blocker for the target in slot 2. For $n=4$, a nonadjacent pair gives the lower bound two.

For positive supports alone, put all identifiers at distinct vertices of a strictly convex polygon and permit a straight segment between two vertices to select its endpoint tokens. No third vertex lies on that segment. Every pair is then available with one such gesture. The polygon positions are display positions; the labels still refer to the original vectors and equation (11) supplies the reading. This does not claim that polygon coordinates equal vector coordinates. It also does not silently give the negative capabilities the same access.

These dependencies are not merely graphic dependencies renamed. The configuration has no dependent singleton or pair, has rank two, and every triple is dependent. A graph with those dependencies could have no loops or parallel edges. A simple graph of rank two has either one edge-bearing connected part on three vertices, with at most three edges, or two one-edge parts, with at most two. Thus no graph realizes this dependence data for $n\ge4$.

![Different generated families require different selection access](Q157-families.png)

## 8. A new source that changes the actual choice

Take the following further vector source over $\mathbf F_2$:

\[
a=(1,0,0,0),\quad b=(0,1,0,0),\quad c=(1,1,0,0),\quad
d=(0,0,1,0),\quad e=(1,0,1,0).
\]

Only the matrix and field are supplied to the generator. The following families are output, not a workload table supplied by the person. In this section $bc$ denotes $\{b,c\}$, and a list such as $bc,de$ denotes two alternative sets.

| Target | Positive supports $H_e$ | Blocking deletions $K_e$ |
|---|---|---|
| $a$ | $bc, de$ | $bd, be, cd, ce$ |
| $b$ | $ac, cde$ | $c, ad, ae$ |
| $c$ | $ab, bde$ | $b, ad, ae$ |
| $d$ | $ae, bce$ | $e, ab, ac$ |
| $e$ | $ad, bcd$ | $d, ab, ac$ |

For completeness, $a,b,d$ are independent, $c=a+b$, and $e=a+d$. Every linear dependence is a sum of the two independent relations $a+b+c=0$ and $a+d+e=0$. Its nonzero supports are $abc,ade,bcde$, all inclusion-minimal. Deleting each possible distinguished conclusion from those three sets gives exactly the positive column. Taking minimal hitting sets gives the negative column by Theorem 1.

### 8.1 All five maximal one-interval options

| Supported bundle | A checked order |
|---|---|
| $W_a$ | $a,b,c,d,e$ |
| $W_b,B_d,B_e$ | $b,a,c,d,e$ |
| $W_c,B_d,B_e$ | $c,a,b,d,e$ |
| $W_d,B_b,B_c$ | $b,c,e,a,d$ |
| $W_e,B_b,B_c$ | $b,c,d,a,e$ |

![The generated maximal bundles and their line witnesses](Q157-five-vector.png)

These alternatives concern different native actions. For example, the second line supports every recovery of $b$, and every minimal loss pattern that prevents recovery of $d$ or $e$.

**Proof that the list is complete.** Singletons impose no ordering condition. Thus $B_b$ and $B_c$ both impose just the pair adjacencies $ad,ae$; call this requirement $L$. Similarly $B_d,B_e$ impose $ab,ac$; call it $R$. Their native meanings differ even though their feasible-layout sets agree.

$B_a$ demands the adjacency cycle $b-d-c-e-b$, impossible in a line's adjacency path. $L\cup R$ demands four neighbors of $a$, also impossible. $W_a$ together with $L$ demands triangle $a,d,e$, and together with $R$ demands triangle $a,b,c$.

No two distinct positive capabilities fit. The dependence-preserving permutations exchanging $b,c$, exchanging $d,e$, and exchanging those pairs reduce the proof to three cases:

1. $W_a,W_b$ require adjacent pairs $bc,ac$, using both neighbors of $c$. The required interval $cde$ would need a neighbor of $c$ from $\{d,e\}$, which is impossible.
2. $W_b,W_c$ require intervals $cde,bde$. These length-three intervals overlap in exactly $de$; their union is a four-slot interval with $b,c$ at opposite ends. The remaining token $a$ cannot be adjacent to both, as $ac,ab$ require.
3. $W_b,W_d$ require $ac,ae$, forcing $c,a,e$ consecutively. The required interval $cde$ would omit the intervening $a$.

$W_b,W_c$ each conflict with $L$ by demanding three neighbors of $a$; their displayed orders realize $R$. The symmetric statement holds for $W_d,W_e$. Every blocker-only feasible bundle extends one of the displayed bundles. This proves exactly the five options. ∎

### 8.2 A combined design

Use order $a,b,c,d,e$ with at most two intervals. Every blocker has size at most two. Each three-element positive support lies in $bcde$, so it also has at most two runs. All ten capabilities fit. One interval cannot suffice by §8.1, so two is optimal for this source.

This is a statement about the exhibited order, not every order. For instance, an order placing $a$ in slot 2 can put a required three-element support in slots 1,3,5. A relaxed device still needs a checked layout.

### 8.3 Native trial before answering

Use the order $b,a,c,d,e$. For a fresh functional $\phi$, write $y_x=\phi(x)$.

- Brush $a,c$. The native witness is $b=a+c$, so the result is $y_b=y_a+y_c$.
- Brush $c,d,e$. The other native witness is $b=c+d+e$, so $y_b=y_c+y_d+y_e$.
- Brush $a,b$ as a loss set for target $d$. Only $c,e$ remain available. The functional with coordinate row $(1,1,1,0)$ is zero on $c,e$ and one on $d$. Thus the zero functional and this functional agree on retained data but disagree on the target. Restoring $a$ gives $d=a+e$; restoring $b$ gives $d=b+c+e$. The loss set is inclusion-minimal.

These are checked readings of the original vectors. As a numeric trial, $\phi$ with row $(1,0,1,0)$ gives $(y_a,y_b,y_c,y_d,y_e)=(1,0,1,1,0)$. Both displayed formulas give $y_b=0$.

### 8.4 Re-description and changed law

An invertible linear coordinate change preserves and reflects span membership, so it transports every support, blocker, and feasible bundle. Renaming graph vertices or vector identifiers likewise transports the result. The full set of options is invariant in this sense. A lexicographically selected witness order is not claimed to be invariant.

Now keep the same identifiers and ambient space but change the last vector to $e=(0,0,0,1)$. Only $abc$ remains minimally dependent. The generated positive families are $H_a=\{bc\},H_b=\{ac\},H_c=\{ab\}$; targets $d,e$ have no alternative support. All nontrivial blockers for $a,b,c$ are singletons. The new exact maximal bundles are

\[
\{B_a,B_b,B_c\}\cup S,\qquad S\in\binom{\{W_a,W_b,W_c\}}2.
\tag{14}
\]

Orders $b,c,a,d,e$, $a,b,c,d,e$, and $b,a,c,d,e$ realize respectively the positive pairs $\{W_a,W_b\}$, $\{W_a,W_c\}$, and $\{W_b,W_c\}$. All three together demand a triangle of adjacencies and fail. The displayed tokens $d,e$ remain; their status is “recovery already unavailable,” not a spurious vacuous recovery capability.

### 8.5 Growth changes the frontier again

For independent $a,b_1,\ldots,b_m$, take the binary configuration

\[
E_m=\{a,b_i,c_i=a+b_i:1\le i\le m\}.
\]

Its minimal dependencies are $\{a,b_i,c_i\}$ and $\{b_i,c_i,b_j,c_j\}$ for $i\ne j$. To see completeness, a dependence must choose both or neither of $b_i,c_i$ for each $i$, to cancel its independent $b_i$ coordinate. One chosen pair needs $a$; two pairs cancel their $a$ coordinates. Any larger dependence extends one of these.

Thus $H_a$ consists of the pairs $b_ic_i$. Each $H_{b_i}$ consists of $ac_i$ and the triples $c_ib_jc_j$, $j\ne i$, with a symmetric formula for $H_{c_i}$. For $m\ge3$, two of those triples meet only at $c_i$. If both are intervals, they extend from $c_i$ in opposite directions; the pair $ac_i$ would require a third neighbor. These positive capabilities fail.

$K_a$ chooses one token from each pair $b_ic_i$. For $K_{b_i}$, either delete $c_i$, or delete $a$ and one token from every other pair. Restricting the interval requirements to two pairs gives the four adjacency requirements of a four-cycle. Deleting columns preserves intervalhood, so these blocker capabilities fail for $m\ge3$. The only nontrivial maximal one-interval bundle is therefore $\{W_a\}$, realized by grouping each pair $b_i,c_i$.

The five-token case $m=2$ has five maximal bundles; every $m\ge3$ has this single surviving bundle. New dependence structure changes the menu. The larger input is not merely assigned a larger copy of a preset question.

## 9. A dialogue with checked branches

The following is a generated decision dialogue for §8, after the native trial. The quoted replies are possible answers, not answers assumed from the person.

**Designer:** “Here are two ways to recover $b$: select $a,c$, or select $c,d,e$. On this line you can also select every minimal loss set that prevents recovery of $d$ and $e$. Try both recoveries and the loss set $a,b$. Which capabilities need to remain available?”

| Possible reply | Checked consequence |
|---|---|
| “Every recovery of $b$, and the loss tests for $d,e$.” | Keep $b,a,c,d,e$. The selected sets are exactly the intervals listed in §8.3 and the certificate table. |
| “Every recovery of $d$, with its compatible loss tests.” | Use $b,c,e,a,d$. It supports $W_d,B_b,B_c$. For instance $ae$ is adjacent and $bce$ is a prefix. |
| “I need every recovery of both $b$ and $d$.” | A fixed one-interval line is impossible by the $W_b,W_d$ proof. Offer the checked two-interval order $a,b,c,d,e$; it supports all ten capabilities. If one interval is fixed, ask which universal capability can be relaxed. |
| “Only those two specific formulas $b=a+c$, $d=a+e$ matter.” | This is a weaker promise. Order $c,a,e,b,d$ supports both chosen premise sets $ac,ae$. Do not continue asserting the obstruction for the stronger universal capabilities. |
| “I want both blocker meanings $B_b,B_c$.” | Their feasible-layout sets agree. Provide both readings in one witness order; there is no layout choice between them. Their different singleton deletions remain semantically distinguished. |
| “I care about $B_a$.” | Its four-cycle of required pairs defeats every one-interval line, even alone. Show those pairs before asking whether two intervals or a different access primitive is permitted. |
| “I want to inspect whole minimal dependencies, rather than recovery or loss.” | Apply the alternative principle in §10, retaining the changed intended result type explicitly. Do not silently relabel it as recovery. |
| “None of these matters to me.” | No preference over this class was learned. Preserve the source and the generated alternatives, and ask for another candidate-generating principle or an actual purpose. The construction has no theorem forcing a person's interest. |

For a newly edited graph or vector configuration, the demonstration reruns the same generator and layout search before offering options. It does not reuse the five-vector menu. The browser limit of seven native identifiers is a declared computation/display limit, not the theorem's input bound.

## 10. Why an additional principle is necessary

There are two separate facts.

**Preference non-identifiability.** Fix exactly the same source and device. One person can prefer a recovery activity and another a loss activity without contradicting any source law. A function of source and device alone has the same input in both cases and cannot be guaranteed to recover both preferences. Randomization cannot guarantee opposite preferences from identical data either. The construction therefore offers alternatives and evidence; it does not infer an intended use.

**Same-input mathematical ambiguity.** On a matroid closure, another transferable principle generates all inclusion-minimal dependent sets

\[
\mathcal D=\min_{\subseteq}\{S\subseteq E:\exists e\in S,\ e\in\operatorname{cl}(S\setminus\{e\})\}.
\tag{15}
\]

It offers one universal capability: select every member of $\mathcal D$ as a whole minimal dependency, meaning a cycle in a graph or a minimally dependent vector relation. Each minimal pointed support $(A,e)$ gives $A\cup\{e\}$; forgetting which assertion was the conclusion deduplicates the circuit sets. This is a different result type, not a different encoding of the same promised action.

On the very same $C_n$ source, (15) gives only $E$. Selecting the whole cycle fits every line. The positive/negative certificate policy instead derives the endpoint-dependent detours of §6. On the rank-two source, (15) gives every triple; for $n\ge5$, three intervals are required, while positive recovery supports alone need only two. Both policies respect the native mathematics and isomorphisms. The source does not choose between them.

The declared principle in (1) makes complete exploration of minimal sufficiency and minimal loss attainable. Equation (15) makes exploration of whole minimal dependencies attainable. Neither establishes that every other possible interest has been offered.

There is also no invariant unique preference among symmetric targets. Cycle automorphisms act transitively on edges; an automorphism-invariant selected subset of edges must therefore be empty or all edges. For $n>2$, it cannot select exactly two favored recovery targets. Returning every bundle in (9) respects that symmetry; choosing an unexplained favored pair does not.

## 11. Scope of impossibility and explicit alternatives

The impossibility proofs concern the conjunction of: a fixed layout, one selectable token per native identifier, direct set-valued decoding, the specified interval budget, and universal access to every certificate of each chosen capability. They do not establish an impossibility of visualizing the subject or of storing its complete information.

Several alternatives are fully constructive:

1. **More intervals.** The exact budgets are two for all cycle capabilities, two for all ten capabilities of §8, and (13) for the rank-two families. The supplied orders and run proofs give the operations.
2. **A square or a circle with different gestures.** The control has the row/column square; cycle detours have circular arcs; rank-two positive supports have straight chords. Each claim is limited to the actual supported capabilities.
3. **An atlas with repeated native identifiers.** For every pair $(c,A)$, $A\in\mathcal R_c$, create a separate row listing exactly the members of $A$, with its capability and native witness beside it. Selecting that row returns those identifiers. This realizes every generated capability using $\sum_{c,A}|A|$ selectable token records, plus row labels and evidence. It violates the single-token-per-identifier restriction and is not excluded by the line theorem.
4. **Symbolic selection.** A displayed, checkable expression such as `select {a,c}` can tie an interval operation if the device treats evaluation of that expression as a permitted primitive at the same cost. If typing or interpreting the expression costs more, charge it. Distinct symbolic codes alone do not supply either primitive.
5. **A different universal promise.** Choosing one preferred support per target, or rebuilding the layout after each request, changes the specification. The two-formula branch in §9 gives a concrete combined witness under a weaker promise.

Passive evidence can be printed alongside a selectable track. Such printing does not create another permitted selectable token, unless the device explicitly enables that additional access. Conversely, a click that automatically highlights a disconnected answer set is a genuine access change; it cannot be used to claim success under the original direct-interval promise.

## 12. Work charged and comparisons

Let $n=|E|$, let $T_{\mathrm{ent}}$ bound one entailment/closure operation, let $M=\sum_c|\mathcal R_c|$, and let $m\le2n$ be the number of nontrivial capabilities.

- **Translation:** reading graph endpoints costs the input size; reading an $r\times n$ matrix costs its encoded entries. Constructing the graph-equality or vector-functional interpretation is an explicit mathematical step with proofs in §4. A general finite satisfaction table with $t$ rows costs its $tn$ entries to inspect.
- **Generation:** cache closure for all $2^n$ premise subsets. Minimality tests add $O(n^2 2^n)$ elementary checks. Direct table evaluation gives a coarse $O(tn2^n)$ closure cost. Native certificates add their output and verification costs.
- **Layout:** permutation enumeration costs $O(n!\,nM)$ for direct run tests. There can be many distinct profiles. The reference implementation compares these profiles for maximality and enumerates the $2^m$ possible capability bundles to identify all minimal obstructions. These costs are charged; no polynomial total-time claim is made.
- **Space and evidence:** the line uses $n$ selectable tokens. A diagram does not make the native data, support lists, coefficients, or countervaluations free. Storing all of them can dominate the line itself.
- **Reader work:** target choice, finding a desired certificate, reading native data, checking the witness, and executing the selection are different costs. A graph path needs its endpoint incidences checked. A linear recovery needs its coefficients and arithmetic checked; evaluating a support of size $s$ uses $s$ scalar multiplications and a sum. A blocker also carries one countervaluation and restoration witnesses.

One can use on-demand evidence or a faster feasibility algorithm without changing the theorems. One cannot remove those costs by calling the output a diagram. No empirical human-speed or learning advantage is claimed.

| Comparison | What it gives | What is added here |
|---|---|---|
| List native operations | A primitive operation inventory | Positive and negative certificate activities are derived even when no commands are supplied. |
| Derive terms, experiments, or quotients | New semantic readings, subject to a chosen language | Exact native certificate families, their universal access promises, and a generated feasibility menu with executable figures. A semantic derivation alone is not a gesture proof. |
| Cover a supplied workload | Choose views for already-selected requests | No requests or weights are given here. All targets and both certificate polarities are generated first. |
| Elicit finite preferences from an answer table | Ask useful questions about an already-specified option set | Here the native answer sets, options, conflicts, and evidence must be constructed and paid for before elicitation. Once constructed, ordinary elicitation may be used. |
| Give every native element a distinct code | Preserve identity | The control and §8 show that identical information capacity can coexist with incompatible exact selections. |
| Symbolic method with the same access | The same native readings and selections | It ties. The result is about specified access and generated activities, not an intrinsic superiority of spatial notation. |

The linked project results have corresponding boundaries. Q124 derives congruences and experiments while leaving geometric realization of labels outside its result [1]. Q128 separates a bounded general synthesis theorem from a narrower executable and evaluates portfolios under supplied workloads and costs [2]. Q141 assumes a purpose and primitive readings, then derives coverage requirements and their witnesses [3]. The present addition is the complete composition **before elicitation**: semantic interpretation, generation of both certificate families, exact access requirements, maximal jointly feasible options, native demonstrations, and an honest boundary on interest inference. None of the closure, transversal, or consecutive-ones primitives is claimed as a new mathematical discovery.

## 13. Reproduction and closure of the request

The Python implementation has no third-party dependencies. Run from the extracted directory:

```bash
python3 q157.py --self-test --out Q157-checks.json
python3 q157.py --input examples/five-vectors.json --out five-line.json
python3 q157.py --input examples/five-vectors.json --intervals 2 --out five-two-intervals.json
python3 q157.py --input examples/changed-law.json --out changed-line.json
python3 q157.py --input examples/rank-two-five.json --intervals 3 --out rank-two.json
```

Input formats are documented in [README.md](README.md). Graph and vector records carry their native data; a `truth` input supplies a finite satisfaction relation directly. Exact rational coordinates use integers or rational strings, never floating-point JSON values. Prime fields use an integer `p`; `p=0` means the rationals. The generator receives no desired target, activity list, figure menu, or preferences.

The saved Python checks establish:

- the four-state control across all 24 orders, including the duplicate-command and square alternatives;
- semantic agreement with explicit binary valuations for all 64 simple graphs on four named vertices, and direct versus transversal blocker generation;
- interval semantics against explicit interval sets on 1 through 7 slots;
- the exact cycle frontiers for sizes 3 through 7;
- the exact rank-two frontiers and interval budgets for sizes 4 through 6;
- all 120 orders of the five-vector source, with every positive and negative native certificate;
- invariance under an invertible coordinate change and identifier permutation;
- the changed-law frontier, the seven-token fan frontier, and the empty/tautological/unavailable cases.

These checks supplement the uniform proofs in §§2–8. The independent audit also checks all 256 three-atom truth models by testing every proper subset, and 160 rational-span cases by determinant/minor rank calculations. The JavaScript native checker passes 164 sources, 12,994 selection trials, and 29,196 native certificate checks. Python and JavaScript agree on 18 fixture/budget combinations. The demonstration’s pointer and keyboard handlers pass DOM-event functional tests; a rendered-browser test was unavailable. Static figures were visually inspected. These validation scripts are included.

The browser demonstration independently implements the generation and layout computations over finite fields and finite graphs, and permits genuinely edited sources within its stated bound. It draws only the interval actually selected; it does not replace a failed gesture with an automatically chosen answer.

| Requested issue | Resolution |
|---|---|
| Derive uses before a target query | The all-target positive/negative certificate policy, Theorem 1. |
| Expose the added mathematical choices | Semantic adapters, universal alternative access, device, and policy are explicit in §1. |
| Determine consequential differences | Feasible-display sets and complete maximal/minimal bundles, §3. |
| Demonstrate original meanings | Paths, cuts, coefficients, counterfunctionals, and the native trial, §§4 and 8. |
| Handle the known control and its changes | Exact line obstruction, square, duplicate command, and relabelling, §5. |
| Transfer beyond the control | Uniform graph/vector classes; cycle triples; nongraphic rank-two dependencies; five-vector and growing-fan frontiers, §§6–8. |
| Test re-description and changed laws/devices | §8.2, §8.4, and reproducible checks. |
| Preserve real alternatives | All maximal feasible bundles; aliases retain distinct native meanings. |
| Admit ambiguity and define coverage | Same-input policy ambiguity and preference non-identifiability, §10. |
| Scope impossibility and show escapes | Exact access restrictions and checked alternatives, §11. |
| Charge all stages and compare baselines | §12. |
| Supply proof, figures, executable construction, dialogue | This document, static figures, complete Python/JavaScript, interactive demonstration, and §9. |

No theorem here remains contingent on eliciting the person's scores or inventing a missing geometric reader for the claimed device. What remains open in a conversation with a person is their preference, which the source cannot determine and the construction deliberately does not fabricate.

## References

1. [Q124 — Discovering readings before selecting a task](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q124.md), inspected at commit `253aed4`.
2. [Q128 — Discover collections of related views and carry their witnesses](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q128.md), inspected at commit `253aed4`.
3. [Q141 — Deriving gaps in the readings of a diagram family](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/archive/docs/research/addressed/Q141.md), inspected at commit `253aed4`.
4. K. S. Booth and G. S. Lueker, [Testing for the Consecutive Ones Property, Interval Graphs, and Graph Planarity Using PQ-Tree Algorithms](https://www.cs.uoi.gr/~loukas/courses/grad/Algorithmic_Graph_Theory/index.files/Booth-Lueker-PQtrees.pdf), *Journal of Computer and System Sciences* 13 (1976), 335–379. [DOI](https://doi.org/10.1016/S0022-0000(76)80045-1). Used only for the supplied-matrix feasibility algorithm; all required equivalences are proved above.
5. B. Ganter and R. Wille, [Formal Concept Analysis: Mathematical Foundations](https://link.springer.com/book/10.1007/978-3-642-59830-2), Springer, 1999. Background on satisfaction-based closure; the closure properties used here are proved in §1 rather than assumed from this reference.
