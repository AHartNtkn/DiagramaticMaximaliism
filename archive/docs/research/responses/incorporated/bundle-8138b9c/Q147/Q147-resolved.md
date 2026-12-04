# Q147 resolved: compile source interventions into checked diagram operations

## Result and scope

There is a uniform, source-detached construction for **finite ordered acyclic calculations of bounded edge span**, over either the Boolean semiring or the field F₃. It derives a finite display of transfer matrices, a rule for changing that display, a reader for endpoints selected after construction, and a decoder for source-level evidence. Its size is unbounded in the number N of native vertices; the useful structural parameter is the maximum edge span w in the declared order.

For fixed w, the explicit construction retains O(N) scalar data, supports any finite sequence of declared vertex/channel disables and restores, and takes O(log N) scalar work for an edit followed by a truth/coefficient query. No source access occurs after construction. A requested route or arithmetic certificate is charged separately. The Boolean and field constructions use the same transfer-matrix invariant; they have different arithmetic and evidence rules.

This is a structural sufficient condition with an effective compiler, not an assertion that arbitrary source semantics admit a compact reader. The two-hub examples prove why information sometimes must be added. A finite-inspection example proves why sufficient information can still exceed a prescribed reader's budget. The construction is a symbolic matrix-product data structure rendered as explicit, inspectable instructions; its advantage is the derived operation, evidence decoder and stated scope, not a separation from symbolic algorithms.

The accompanying `producer.py`, independent `checker.py`, `controls.py`, `verify.py`, examples, transcripts and offline `diagram.html` implement and check the claims below. Mathematical proofs establish the unbounded statements; finite tests check the implementation.

## 1. The contract and recipient language, fixed before the examples

### 1.1 Native contract

A source description declares:

- A finite list of distinct vertex or coordinate names.
- Native adjacency or weighted linear dependencies, and their interpretation.
- A fixed universe of named intervention targets. An intervention sets one enable bit to 0 or 1; a sequence uses the last assigned value for each target. A deletion-only task restricts the available assignments to 0.
- Endpoint queries and the answer/evidence contract. An invalid name is rejected. A disabled endpoint has zero reachability/transfer. An enabled endpoint reaches itself by a length-zero path; its own impulse coefficient is 1. A strict-order reader additionally requires unequal endpoints.

“Restore a channel” refers to a channel whose coefficients were available at construction. Supplying a previously unknown edge, vertex or summand is new source information and requires charged input or a new construction.

The answer contract is

\[
\operatorname{Read}(\operatorname{Edit}_\sigma(\operatorname{Build}(S)),q)
=\operatorname{Answer}(\operatorname{Apply}_\sigma(S),q)                 \tag{1}
\]

for every allowed finite sequence σ and every later chosen endpoint query q. Evidence additionally requires a returned certificate accepted by the declared native verifier for the changed source. Equality of answers alone does not establish that second contract.

### 1.2 Display and charged storage

The recipient has finite labelled scalar cells, bit switches, tables of source-derived coefficients, and matrix cards indexed by integer intervals. A card displays all of its scalar entries. References to children are explicit interval references or the fixed midpoint rule. A working row/vector and an output panel are available.

All source-dependent label bytes, coordinates, table entries, program bytes, pointers and retained certificates count as storage. The implementation uses a fixed layout determined by N and w; positions encode no additional source choice. Exact real-valued coordinates are not an uncharged information channel. The program is uniform; compiling a source-dependent answer into a program would still count its bits.

The primitive scalar/card language is:

| Instruction | Declared cost |
|---|---:|
| Read or write one Boolean or F₃ scalar | One scalar inspection or write |
| Apply Boolean OR/AND or F₃ addition/multiplication | One arithmetic inference |
| Inspect/follow an interval reference; compare or update an address | One address step, using O(log(2+N+w+L))-bit addresses (O(log N) for fixed w and indexed names) |
| Set one enable mark | One bit write, plus the rule's recomputation |
| Emit one vertex name/index or one certificate scalar | Its output length; labels are not free |
| Read original native input | Separately charged source ingestion/access |

There is no primitive “compute reachability”, “read a whole matrix”, or “discover a surviving route”. Matrix multiplication expands into the displayed scalar equations. The corresponding logarithmic-word RAM can also use word arithmetic, shifts and indexed lookup. Section 9 accounts for the faster symbolic implementation available with those operations; it does not charge an entire lookup table as one retained bit.

The compiler may ingest the native source once. Afterwards the recipient has only this display, its explicitly charged retained data, and the user's intervention/query inputs. Re-reading a retained coefficient is a storage inspection, not another access to the original source. Copying the source into retained storage is permitted and charged.

### 1.3 Meaning of updating an existing view

The same named endpoints and original questions are preserved. The augmented view adds enable marks, retained coefficients, transfer cards and a current answer/evidence panel. Its reader is the explicit procedure below. An old unmodified comparison is not labelled as a current comparison.

This distinction matters if the original drawing materializes every reachability comparison. Deleting the middle vertex of a directed chain changes Θ(N²) comparisons between the two sides. A contract requiring every such comparison mark to be rewritten immediately has a Θ(N²) output-write lower bound. The logarithmic guarantee is for a queryable updated view, with endpoints selected afterwards; it is not a guarantee for repainting an entire explicit all-pairs relation. If retaining the original explicit figure is required, its original storage is added to all totals. It may remain as a labelled initial reference, while the current reader uses the updated cards.

## 2. What an information repair must preserve

Fix the names and allowable actions. Associate with a native state s its future answer function

\[
R_s(\sigma,q)=\operatorname{Answer}(\operatorname{Apply}_\sigma(s),q),
\]

including legal/illegal action results if legality varies. If two states produce the same prepared recipient state but have different R, no deterministic detached update/read program can be correct for both. The same initial state and same user instructions give the same inspection transcript and result, contradicting the unequal required answers.

For answer-only tasks, equality of R is a semantic equivalence preserved by every action: prepend that action to each future sequence. A finite quotient can therefore implement answers and transitions by finite tables. This does not supply an efficient reader, a small quotient, or native evidence. If certificates are relational rather than uniquely prescribed, a class also needs a certificate choice valid for every source it identifies. A stable answer quotient alone need not admit such a choice.

For explicit finite deterministic tables, start by grouping states with equal current query answers and legal-action results. Repeatedly split a group when the target groups of a named action differ. At stability, induction on sequence length proves answer preservation; a split supplies a finite distinguishing continuation. With M states, A actions and Q explicitly tabulated queries, there are at most M−1 strict refinement rounds. A direct implementation uses O(M(A+Q)) entries per round plus grouping/sorting costs. Its entire transition table and generated rules are charged. Exhaustive search over bounded recipient programs or a supplied finite design menu is also decidable by evaluating each candidate and checking the finite invariant; this does not make an unbounded program search a decision procedure.

The repository's finite engines already separate these obligations: `portfolio_requirements` computes a stable observation/action partition but explicitly leaves inspection, control and evidence implementations to a subsequent construction; `cross_stage_composition` searches the finite designs and rules supplied by its caller. Their documented scopes are cited in Section 10.

### An effective-reader deficit without missing information

Display r bits s₁,…,sᵣ and ask for their parity. The display is injective: no source information is missing. Nevertheless any deterministic reader limited to fewer than r individual bit inspections fails on some input. Follow its all-zero transcript and change one unread bit. The same transcript now needs the opposite answer.

For one fixed query, a repair is one precomputed parity mark: r construction inspections, one retained bit, one query inspection. For later arbitrary factor-matrix endpoint pairs, either permit the full parity calculation or retain the resulting query table. This is a computation/inspection constraint, whereas the two-hub example below has indistinguishable complete prepared displays. `controls.py` verifies the finite inspection adversary as well as the algebraic examples.

## 3. Required controls

### 3.1 Two hubs: exact information loss and attainable repair

Let inputs be x₁,…,xₙ, outputs y₁,…,yₙ, and hubs h₀,h₁. Include every xᵢ→hₖ and hₖ→yⱼ. Also include xᵢ→yⱼ exactly when Bᵢⱼ=1.

The strict reachability order is precisely the relations xᵢ<hₖ, hₖ<yⱼ and xᵢ<yⱼ. Distinct inputs, distinct outputs and the two hubs are incomparable. It is independent of B. Deleting an input or output merely removes its comparisons. Deleting one hub leaves the other hub's route between every surviving input/output pair. Consequently the full labelled initial order **and the full labelled order after every individual vertex deletion** are identical for all 2^(n²) matrices B.

After deleting both hubs, the only possible route xᵢ→yⱼ is the direct native edge, so the answer is Bᵢⱼ. Distinct B and B′ differ at some subsequently selected pair. Their prepared recipient states must therefore be distinct. Distinguishing 2^(n²) possibilities needs at least n² additional bits in the worst case. Variable-length encodings do not evade this: there are only 2^(n²)−1 binary strings shorter than n² bits. Any B-dependent arrangement, label or preloaded code contributes to those bits.

Retain B itself. For live endpoints, answer

\[
 d_{x_i}d_{y_j}\bigl(d_{h_0}\lor d_{h_1}\lor B_{ij}\bigr).
\]

The n² source-dependent bits attain the lower bound; intervention masks, address/label data and workspace are separately charged. A positive certificate is xᵢ→hₖ→yⱼ for an enabled hub, or the direct edge when both hubs are disabled. Each listed edge is justified by the native construction or the retained B entry.

Deleting the two hub elements from the *old order* instead leaves every xᵢ<yⱼ comparison. It is wrong at every zero entry of B. This explicitly distinguishes induced native adjacency from the restriction of its earlier transitive closure.

**Rank promise.** If B has rank r over F₂, construct B=UV with U of shape n×r and V of shape r×n by elimination. Retaining 2nr bits answers an arbitrary later entry by

\[
 B_{ij}=\bigoplus_{k=1}^r U_{ik}V_{kj}.
\]

Construction can use O(n³) elementary field operations with ordinary elimination, followed by a checked product. Reading one entry takes O(r+1) inspections/inferences. XOR is already expressible in the declared language: for bits x,y, x XOR y = x+y+xy modulo 3. Ignoring dimension metadata, this improves storage when 2nr<n²; it does not contradict the unrestricted lower bound. These are F₂ factors of the **adjacency-bit matrix**, not Boolean path-composition factors. A single nonzero factor term is not a path certificate: the full parity must be checked. Once parity is 1, the certificate is the original direct edge.

### 3.2 A source whose existing order already suffices

Suppose native edges are exactly the covers of a finite order P. This hypothesis must be supplied as part of the native class or checked from adjacency. An arbitrary transitive DAG does not qualify.

For surviving x<y and deletion of h:

- If h is not strictly between x and y, a native route from x to y never needs h.
- If x<h<y, a surviving native route exists exactly when

\[
 \exists z\;(x<z<y\ \land\ z\parallel h).                            \tag{2}
\]

**Proof of necessity.** Take a saturated chain from x to y avoiding h. If every vertex on it were comparable with h, the chain would start below h and end above h. A consecutive pair u≺v would cross from u<h to h<v. Then u<h<v contradicts that u≺v is a cover.

**Proof of sufficiency.** Choose z as in (2). Finite-order saturated chains x→z and z→y exist. A chain from x to z through h would give h<z; one from z to y through h would give z<h. Both contradict incomparability. Their concatenation avoids h and consists of original cover edges.

Testing (2) takes O(N) order-bit inspections for one pair. To recover a route, construct saturated chains in the original order: repeatedly select a minimal element of the current strict interval. A linear scan of a finite candidate set finds a minimal element by replacing the current candidate whenever a smaller one is inspected. Repeating takes O(N²) order inspections. Checking that a proposed edge u→v is an original cover takes O(N) tests for an intermediate vertex; a k-edge route thus has an O(kN) checker using only the order. Alternatively derive and store all covers in O(N³) construction work and O(N²) bits, giving O(k) retained-adjacency checks.

For example, the diamond x≺h≺y and x≺z≺y retains x→z→y after deleting h. The three-element chain x≺h≺y loses its only x-to-y route. Both outcomes follow from (2); restricting the old order gives the wrong answer for the chain.

This also supports repeated deletions when each current order is recomputed correctly. If G is a cover DAG, G−F is again the cover DAG of its *own* reachability order: a surviving native edge cannot acquire a longer alternate route that did not previously exist, and a cover comparison must have a one-edge route. Thus apply (2) to the current order at each step. Updating every pair by this test costs O(N³) inspections and up to O(N²) writes per deletion. No extra source-dependent information is required; the permitted reader work is substantial. The covers of the naively restricted old order must not be substituted for native edges.

### 3.3 Linear channels over F₃ and the basis issue

Let A:X→F₃ᵐ and C:F₃ᵐ→Y. Write uₖ=C eₖ and vₖᵀ=eₖᵀA. Named coordinate k contributes uₖvₖᵀ, so for enabled-channel bits d:

\[
 M(d)=C\operatorname{diag}(d)A=\sum_{k=1}^m d_k u_kv_k^T.             \tag{3}
\]

The current composite does not determine channel interventions. The scalar contributions (1,−1) and (0,0) both sum to 0, while disabling the first channel leaves −1 and 0 respectively.

Retain all m outer products, using mpq field entries for dim Y=p and dim X=q, or retain their factors using m(p+q) entries. A materialized current composite adds pq entries. Setting dₖ to d′ₖ updates it by

\[
 M\leftarrow M+(d'_k-d_k)u_kv_k^T.
\]

The work is O(pq) per changed channel; a repeated assignment is a no-op. For a set of changes sum the corresponding updates. A coefficient-only reader without the composite can sum its m active terms in O(m) arithmetic. An arithmetic certificate lists the terms and their checked sum, including zeros and cancellations. An unweighted dependency path certifies possible influence along that route, not the total coefficient: 1+(−1)=0 despite two surviving routes.

A change of basis must transport **the named intervention**, as well as the composite. With x′=Px, z′=Tz and y′=Qy,

\[
 A'=TAP^{-1},\quad C'=QCT^{-1},\quad E'_k=TE_kT^{-1}.
\]

The same named source channel is now E′ₖ, generally a dense projector, and

\[
 C'\Bigl(\sum_k d_kE'_k\Bigr)A'=QM(d)P^{-1}.                         \tag{4}
\]

Zeroing coordinate k in the new basis instead uses Eₖ and generally designates a different intervention. For all calculations, coordinate projectors are permuted exactly by monomial basis changes; preserving each coordinate name without relabelling restricts this to diagonal changes.

Concrete F₃ check: A=(1,1)ᵀ, C=(1,2), T=[[1,1],[0,1]]. Then A′=(2,1)ᵀ and C′=(1,1). Disabling the original first channel gives 2. Disabling the newly first coordinate gives 1. Using the transported projector E′₁=[[1,2],[0,0]] gives 2, as required. Retaining the original named summands remains valid across an intermediate basis change; their external matrices do not change. A basis change that destroys the stated sparse recurrence must not silently preserve its old bandwidth claim.

## 4. Structural condition and compiler for an unbounded class

### 4.1 Legal native data

Fix K to be either ( {0,1}, OR, AND ) or F₃. A native description has vertices v₀,…,vₙ₋₁ in a declared order and coefficients aᵢⱼ∈K, zero unless

\[
 0\le i<j<N,\qquad j-i\le w.                                       \tag{5}
\]

The Boolean interpretation is an edge exactly when aᵢⱼ=1. The linear interpretation is the acyclic calculation

\[
 x_j=d_j\left(u_j+\sum_{i<j}a_{ij}x_i\right),                       \tag{6}
\]

with independent external injections uⱼ and named scalar channel xⱼ. Query (a,b) asks for the coefficient of uₐ in xᵦ. For an ordinary circuit with designated external ports, restrict the injection/query choices to those ports; the same algorithm applies. All finite Boolean graphs and F₃ circuits meeting (5) are supported, not merely the examples.

The compiler checks each native edge and its span; missing edges are zero. It does not assume a small width from a drawing. If an order is not already part of the native description, a topological ordering can be computed and its actual maximum span measured. The useful bound is the measured span of that order, not an unproved claim about the minimum achievable span.

### 4.2 Deriving the transfer, rather than guessing an edit

For a query starting at a, put xₐ=dₐ and earlier values 0. For each later j use (6) with uⱼ=0. Just before evaluating j, the required values are exactly

\[
 r_{j-1}=(x_{j-w},\ldots,x_{j-1}).
\]

Values before a or before vertex 0 are zero. Store a w×w transfer matrix Tⱼ, j=1,…,N−1, using zero-based row/column indices:

\[
 (T_j)_{p,p-1}=1\quad(1\le p<w),\qquad
 (T_j)_{p,w-1}=d_j a_{j-w+p,j}\quad(0\le p<w),                       \tag{7}
\]

and put zero elsewhere. The two specified sets of positions are disjoint. Then rⱼ=rⱼ₋₁Tⱼ shifts the already computed values one position and appends the value from the native recurrence. The shift entries mean **the same earlier native value at another register position**. They do not assert native edges.

For w=3 the card is

\[
 T_j=\begin{pmatrix}
 0&0&d_j a_{j-3,j}\\
 1&0&d_j a_{j-2,j}\\
 0&1&d_j a_{j-1,j}
 \end{pmatrix}.
\]

This derivation determines the update rule: changing dⱼ changes only Tⱼ's last column. It leaves the shift entries enabled, since a legal edge may bypass a disabled vertex. Zeroing the entire transfer would incorrectly destroy those bypass routes.

Retain the original coefficients a, because a disabled last column cannot reveal the values needed for a later restore or a native-edge check. Retain the named enable bits and the label-to-index relation. These are precisely the additional semantics passed from the native description to the recipient.

### 4.3 Balanced interval cards

Use the fixed midpoint partition of the leaf interval [1,N). A card for [l,r) stores

\[
 P_{[l,r)}=T_lT_{l+1}\cdots T_{r-1}.                               \tag{8}
\]

For midpoint m, its visible rule is

\[
 P_{[l,r)}[p,q]=\sum_{k=0}^{w-1}
 P_{[l,m)}[p,k]P_{[m,r)}[k,q].                                    \tag{9}
\]

Every arithmetic operation in (9) is in K. The same formula is OR-of-ANDs for graphs and sum-of-products modulo 3 for linear calculations. There is no conversion of cancellation-sensitive field arithmetic into unweighted reachability.

The complete visible instruction is:

1. Set the chosen native enable mark; rewrite the corresponding leaf's last column using (7).
2. Recompute just its ancestor cards by (9). For vertex 0, only its enable mark changes: T₀ is not used.
3. For a requested a<b, select the O(log N) canonical interval cards partitioning [a+1,b+1), in increasing order. Start with dₐeᵀ_{w−1}, multiply that row by each selected card, and read its last entry. Handle a=b and a>b by the declared endpoint convention.

This rule is fixed for all N and all legal sources. Its number of instructions is constant; executing a loop over ancestors or w indices has the stated cost. A batch of k changes can apply the rule k times in O(kw³ log N) Boolean work, or visit each distinct affected ancestor once. Correctness does not assume that the changed routes are disjoint.

## 5. Correctness for every intervention sequence

### Lemma 1: the native recurrence is the requested semantics

In the Boolean case, a surviving path from a to j ends in some enabled native edge i→j, where a≤i<j and i itself is reachable. Conversely such a path to i followed by that edge is a path to j. Induction on j gives the OR/AND recurrence, with xₐ=dₐ. All path vertices are enabled because each native value is multiplied by its enable bit.

In the linear case, expand (6) in topological order. The coefficient of uₐ in xⱼ is dⱼ times the weighted sum of the coefficients at its predecessors. Thus the identical recurrence computes the complete sum of path contributions in F₃, including cancellation. Equivalently, the coefficient is the sum over native directed a-to-j paths of the edge weights times the enable bits of all path vertices. Acyclicity makes that sum finite.

### Lemma 2: the matrix interpretation is exact

Equation (7) gives rⱼ=rⱼ₋₁Tⱼ coordinate by coordinate: columns 0,…,w−2 are copies of the next old coordinate; the last column is the native recurrence. Induction gives, for a<b,

\[
 \operatorname{Answer}(d;a,b)
 =\left(d_a e_{w-1}^{T}T_{a+1}\cdots T_b\right)_{w-1}.              \tag{10}
\]

Initial registers before a are zero, so this formula does not admit spurious contributions from predecessors of the selected source endpoint. A later source endpoint is chosen at query time; it was not fixed when the tree was built.

### Lemma 3: the card invariant survives a gate assignment

Construction establishes (8) at each leaf by (7), and at each parent by associativity. A gate change affects exactly one leaf, except for the separately guarded endpoint 0. Every card whose interval excludes that leaf remains correct. Recomputing successive ancestors establishes (8) at the changed parent from its two correct children. Therefore all cards are correct after the assignment. A no-op assignment leaves the invariant unchanged.

Inducting over an arbitrary finite sequence proves the invariant after every allowed history. Selecting an interval partition and applying associativity then proves (10), hence (1). Interactions are handled by evaluation under the **whole current enable vector**, rather than by combining previously observed singleton answers.

### F₃ refinement: propagate a rank-one change

Changing dⱼ by Δ changes Tⱼ by uvᵀ, where

\[
 u_p=\Delta a_{j-w+p,j},\qquad v=e_{w-1}.
\]

For a parent LR:

\[
 (L+uv^T)R-LR=u(v^TR),\qquad
 L(R+uv^T)-LR=(Lu)v^T.                                           \tag{11}
\]

Propagate the two vectors through the unchanged sibling, then add their outer product to the parent's old matrix. Each level costs O(w²) field operations, giving O(w² log N) per assignment. No inverse is used. This remains correct after earlier changes because each unchanged sibling has its current value. Apply multiple changed leaves sequentially so each step has exactly one changed child. Boolean deletion cannot use subtraction; the Boolean implementation recomputes products.

## 6. Native evidence and its costs

### 6.1 A positive Boolean answer

During the query's row products, record a contributing input register for each positive output entry. Starting at the final last register, follow these choices backwards to select an input/output register pair for each selected interval card.

For a positive entry of an internal card, inspect k=0,…,w−1 until both child entries in (9) are 1. Recursively expand those two entries. At a leaf Tⱼ:

- A shift p→p−1 denotes the same native vertex j−w+p on the two sides; emit no edge.
- A positive transition p→w−1 denotes the enabled native edge v_{j−w+p}→vⱼ; emit that edge.

The product-entry induction supplies a sequence of register transitions. Removing shifts produces a contiguous directed native path with the requested endpoints. Its source vertex is enabled by the query's initial guard; each emitted target is enabled by the leaf factor. This is a native route, not a route through summary-card references.

Let D=b−a and let k be the number of emitted native edges. Without stored pivots, expansion costs O(wD), plus O(w² log N) for the query and its row choices. The certificate uses k+1 vertex indices. A checker reads each consecutive pair's retained coefficient and its endpoint gates in O(k) inspections. Because every edge spans at most w, k≥⌈D/w⌉; for fixed w the expansion work is O(k+log N). Storing one pivot per positive summary entry can reduce expansion to O(D+log N), at an added O(Nw² log(w+1)) bits. The executable uses the no-pivot option and charges its search.

### 6.2 Negative Boolean answers and field coefficients

For either a no-path answer or an F₃ coefficient, output the native recurrence values xₐ,…,xᵦ with xₐ=dₐ. The checker verifies, for each j>a,

\[
 x_j=d_j\sum_{i=\max(a,j-w)}^{j-1} a_{ij}x_i.                     \tag{12}
\]

All earlier values are specified as zero. These equations determine the coefficient uniquely by induction. They certify zero as well as nonzero results, so a cancelled field sum is handled correctly. There are O(D) certificate scalars; generation and checking cost O(w(D+1)), including the singleton case. For a>b the topological order is the certificate of zero. Positive Boolean queries may use the shorter native path instead.

The certificate verifier relies on the source-to-retained-coefficients correspondence established at construction. The independent checker can verify that correspondence against the native input once. After detachment it checks routes/equations against that certified retained table. A hash binds transcript snapshots but is not a proof that a fabricated table matches an inaccessible original source.

### 6.3 No free evidence

A positive route over D ranks has at least D/w edges. Thus a far-endpoint evidence request can require linear output for fixed w. The O(log N) update-plus-query claim is an answer-only claim. The evidence workload and comparisons below include output and checking explicitly.

## 7. Interacting growing families and the two required improvements

### 7.1 Overlapping Boolean alternatives invisible to every singleton order

For N≥4 and w=3, include every edge vᵢ→vᵢ₊₁ and vᵢ→vᵢ₊₂ that stays in range. Add vᵢ→vᵢ₊₃ exactly when bᵢ=1, for an arbitrary vector b∈{0,1}^(N−3).

The initial reachability order is the full labelled chain. After any one vertex deletion, every consecutive surviving pair differs in index by one or two and has a mandatory native edge. Hence every single-deletion order is the restricted chain, independent of b.

Delete vᵢ₊₁ and vᵢ₊₂ and query vᵢ→vᵢ₊₃. There is no surviving intermediate vertex between the endpoints, and forward paths cannot leave and re-enter that interval. Reachability is therefore exactly bᵢ. This proves an additional N−3-bit worst-case information bound even given all singleton orders.

These alternatives overlap: consecutive tests use overlapping intervals, common native vertices and common mandatory edges. Arbitrarily many simultaneous failures are supported by the compiler. A generic “this answer depends on these vertices” set or a table of singleton results loses b; the retained weighted leaves and recomputed products preserve it.

### 7.2 Interacting linear cancellations

For B∈F₃, the composed expression

\[
 f_B(a,b)=B(1-a)(1-b)
\]

has current value and both singleton-disable values zero:

\[
 f_B(1,1)=f_B(0,1)=f_B(1,0)=0,
 \qquad f_B(0,0)=B.                                               \tag{13}
\]

It is realized by four ordered vertices with gates (1,a,b,1), width 3 and edge weights

| Native edge | Weight |
|---|---:|
| 0→1 | 1 |
| 0→2 | −B |
| 0→3 | B |
| 1→2 | B |
| 1→3 | −B |
| 2→3 | 1 |

Indeed x₁=a, x₂=b(−B+Ba), and x₃=B−Ba+x₂. Thus singleton composite snapshots lose a later distinction even in a genuinely composed linear calculation. Concatenate arbitrarily many such calculations at named output/input coordinates to obtain an unbounded width-3 class. The indistinguishability here concerns the exposed external composite, not the entire matrix of transfers between every internal native coordinate. The source-once compiler subsequently supports any endpoint coefficient permitted by the native query interface.

Equation (3) is additive in independent parallel-channel masks. Equation (13) has products of masks from different stages. Retaining and reevaluating a composed transfer factorization handles both; subtracting singleton observed effects from a composite is not a valid general update rule.

### 7.3 Separate resource ledger

Let L be the total encoded native label length. These bounds use ordinary scalar matrix multiplication; all logarithms below may be read as log(2+N).

| Resource | Boolean DAG | F₃ calculation |
|---|---:|---:|
| Native ingestion | O(N+E) scalar fields, plus L label bits and encoded input bytes | Same |
| Compile leaves and product cards | O(Nw³), plus parsing/validation/input length | Same |
| Retained coefficients | Nw Boolean cells | Nw field cells |
| Retained summary matrices, N≥2 | (2N−3)w² Boolean cells | (2N−3)w² field cells |
| Enable bits and declared editability | 2N bits | 2N bits |
| One actual gate change | O(w³ log N) arithmetic and scalar inspections | O(w² log N) with (11) |
| Changed scalar marks | O(w² log N) | O(w² log N) |
| One chosen endpoint answer | O(w² log N) arithmetic/inspections | Same |
| Positive native-path recovery | O(w² log N+wD); output k+1 indices | A path alone does not certify a coefficient |
| Native recurrence certificate | O(w(D+1)) extra work, O(D+1) output scalars | Same |
| Check a supplied native path | O(k) retained coefficient/gate reads | Not the coefficient contract |
| Check recurrence certificate | O(w(D+1)) retained inspections/arithmetic | Same |
| Further source access | 0 | 0 |

Each F₃ symbol can be encoded in two bits. A canonical midpoint tree has an implicit layout, giving O(Nw² log|K|+N+L+log(2+N+w)) bits of data and layout information before workspace and output. An implementation with explicit interval indices/pointers uses O(N) additional address words, hence O(N log(2+N+w)) bits. The supplied JSON additionally pays for its keys, punctuation, decimal addresses, source hash and labels; actual byte lengths are recorded separately. The implementation is not claimed to attain a minimal packed encoding.

For truth queries, working row data uses O(w), with O(log N) range references. An F₃ edit needs O(w) delta-vector data per retained recursion level in a direct implementation. Evidence generation may retain O(w log N+D) temporary certificate/pivot data; this remains within O(Nw²) scalar/address storage for fixed w. Retaining all historical transcripts is optional and charged by their actual length; it is not part of the bounded live device state.

**Growing workload 1, arbitrary later endpoints.** Fix w=3. Perform any sequence of gate assignments, each followed by a truth/coefficient query for arbitrary later selected endpoints. Retained live data is O(N) scalar cells and O(N) address words. Worst-case edit-plus-query work is O(log N). Reading every native adjacency/weight entry costs Θ(N) on the overlapping family, so the former is strictly smaller asymptotically. This comparison is to a complete rescan, not to every possible symbolic algorithm.

There are 2^N enable assignments when all vertices are editable. Materializing an explicit revised picture for each assignment needs at least Ω(N2^N) vertex-status marks; storing all revised all-pairs query matrices costs Θ(N²2^N) entries. Their masks distinguish the states even when some query matrices coincide. The transfer device has O(N) cells for fixed w, or O(N log N) literal indexed bits, and is smaller than either materialization. If only distinct answer pictures are saved, the presence/identity diagonal convention already distinguishes every mask. Precomputing all two-deletion all-pairs pictures alone takes Θ(N⁴) entries. These are costs of literal materialization, not lower bounds against compressed symbolic schemes.

**Growing workload 2, evidence included.** Continue to allow arbitrary later endpoints globally, but consider requests with span D≤⌊√N⌋ that require evidence. With fixed w, worst-case edit-plus-answer-plus-evidence generation/checking is O(log N+√N), below Θ(N) complete rescanning. A full-range path request has the larger, explicitly output-sensitive bound; no sublinear full-path claim is made. A symbolic local native recurrence can tie the short-evidence work, as the next section acknowledges.

## 8. What is supplied and what is derived

| Boundary between descriptions | Supplied by the native/view contract | Derived mechanically |
|---|---|---|
| Graph semantics | Named adjacency; deletion removes the selected vertex and incident edges; original query denotes reachability | Band check, Boolean recurrence, transfer entries, changed leaf, ancestor updates, path decoder |
| Linear semantics | Field and weights; named channel projectors; external input/output convention | Coefficient recurrence, transfer entries, rank-one deltas, full-sum evidence |
| Existing figure | Meaning of its marks and endpoint names; which questions its reader answers | Which native distinctions the allowed future questions need; augmentation by retained coefficients and current query cards |
| Recipient | The scalar/address operations, visible notation and costs of Section 1 | Concrete card layout, loops, answer/evidence implementation and bounds |
| Basis change | The invertible maps and whether the same native summands remain designated | Transported projectors and revised coefficients; rejection of an unjustified sparse-width claim |

The semantic translations are established once for the two declared grammars by Lemmas 1–3. They are not inferred from arbitrary untyped source code. Within the grammar, the compiler takes each source instance and derives the recipient operation; a designer does not separately supply an edit program or a collection of revised pictures.

The structural reason is finite information crossing each cut: only the previous w native values can influence the next recurrence step. Their ordered linear/Boolean transfer composes associatively. Local intervention identity identifies the altered factor. This gives a concrete condition stronger than “some dependency tracker exists”: bounded summaries, a proved composition rule, bounded update incidence, an effective endpoint reader, and a source-level certificate decoder.

## 9. Comparison with applicable symbolic methods on the same device

### 9.1 Retained adjacency and graph failure oracles

Retaining native banded adjacency uses O(Nw) scalar cells. A fresh endpoint traversal or coefficient recurrence can scan the selected interval in O(w(D+1)) time, and an enable bit changes in O(1). For far arbitrary endpoints, the matrix index improves answer work at the cost of O(Nw²) summaries. For a short path/evidence request, direct native traversal can be competitive or cheaper. Both use zero subsequent source access.

For general directed graphs with a **fixed source and at most two failed vertices**, Choudhary gives an O(N)-space oracle with constant Boolean query time and polynomial construction. For a **declared pair set P and at most two failures**, Chakraborty, Chatterjee and Choudhary give O(N√|P|) space and constant query time; all pairs yield O(N²) space. These can outperform this construction for their respective workloads. Their bounded-failure promises do not cover arbitrary accumulated gate assignments, and their Boolean guarantees are not an uncharged path-reporting guarantee. See [R1–R2].

Bounded-treewidth dynamic programming is also a broader symbolic baseline. Korhonen's dynamic decomposition result supports O_k(log N) amortized updates under its width promise. The present fixed-order construction supplies a narrower elementary worst-case bound and a displayed native-evidence decoder; it does not claim a first dynamic reachability result. See [R5].

### 9.2 Factorized provenance and linear updates

An unevaluated semiring expression records alternatives and compositions before a Boolean value or field coefficient loses them. Semiring provenance and factorized query expressions supply established symbolic forms of this principle [R3–R4]. A generic expression DAG need not give a cheap update: a changed input can reach many gates. The balanced bounded-band factorization proved here bounds the summary size and changed ancestor count. A symbolic implementation of precisely that factorization ties the displayed implementation operation for operation.

For independent linear channels, the outer-product update (3) is the direct symbolic baseline and is preferable to inventing an elaborate generic dependency system. For composed calculations, the rank-one propagation (11) avoids rebuilding full field products. The executable uses it. The graph-to-F₂ rank factorization in Section 3.1 is a separate adjacency-bit compression; it must not be substituted for Boolean route algebra.

### 9.3 The faster finite-monoid comparator must be counted

For fixed w and finite K, all w×w matrices form a fixed finite monoid under multiplication. Dynamic finite-monoid product algorithms on a logarithmic-word RAM attain O(log N/log log N) updates and prefix queries; the cited paper also notes support for interval queries [R6, Theorem 2.5 and its discussion of infix queries]. Thus the binary tree is not an asymptotically optimal claim on that device.

A direct charged implementation of the comparison is as follows. Let q=|K|^(w²), a constant for fixed w, and choose arity b≈(log_q N)/3, with a binary fallback for small N. Give each matrix an encoded identifier. Pack b child identifiers into one O(log N)-bit word. Tabulate the product of every contiguous subrange of every b-tuple. The table uses

\[
 O(q^b b^2)=O(N^{1/3}\log^2N)
\]

entries and is charged, even though it is independent of the particular source. Padding uses identity matrices. A point edit patches one child identifier and looks up the parent product at each ancestor. An interval query follows its two boundary paths and uses constant-many interior-subrange lookups per level. The height is O(log N/log log N), with O(N) total retained words for fixed w. Table construction and full scalar expansion of a lookup are separate costs.

The same native-to-transfer translation can feed that symbolic implementation. Its displayed inference is a charged table lookup with an optional expansion to scalar equations. The supplied executable chooses explicit small matrix equations and the binary tree, so a reader can inspect the arithmetic without a large auxiliary table. Its actual bounds are those in Section 7. This is an acknowledged implementation tradeoff, not a lower-bound separation from symbolic algorithms.

### 9.4 Finite exhaustive synthesis

For the one-input/one-output two-hub case, enumerate the eight states (B,d₀,d₁), four named assignments, and observation B∨d₀∨d₁. Stable partition refinement produces five classes: all four B=1 states form one class, while the four B=0 masks are distinct. The two all-enabled states have equal immediate answers and equal singleton answers, but the continuation “disable h₀; disable h₁” distinguishes them. `controls.py` performs this finite computation.

This is a useful exact baseline for a small transition model. For an N-vertex gate universe, an explicit mask enumeration has 2^N states before adding source alternatives or endpoint tables. The compiled transfer rule works uniformly without enumerating these states. It does not solve unrestricted minimal-program synthesis. The supplied Q22 reference gives a stronger general warning: semantic determination can fail to have a reader in a prescribed regular-transducer language, and existence of such a reader can be undecidable under its stated promise [R9]. The present construction establishes effectiveness directly in its declared language.

## 10. References and connection to the supplied project material

The algebraic proofs and cost derivations above are self-contained. The following sources support comparisons and the precise scopes attributed to existing work.

- **[R1]** Keerti Choudhary, *An Optimal Dual Fault Tolerant Reachability Oracle*, ICALP 2016. [Primary paper](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2016.130).
- **[R2]** Diptarka Chakraborty, Kushagra Chatterjee and Keerti Choudhary, *Pairwise Reachability Oracles and Preservers Under Failures*, ICALP 2022. [Primary paper](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2022.35).
- **[R3]** Todd J. Green, Grigoris Karvounarakis and Val Tannen, *Provenance Semirings*, PODS 2007. [Primary PDF](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf).
- **[R4]** Dan Olteanu and Jakub Závodný, *Factorised Representations of Query Results: Size Bounds and Readability*, ICDT 2012. [Primary PDF](https://www.cs.ox.ac.uk/dan.olteanu/papers/oz-icdt12.pdf).
- **[R5]** Tuukka Korhonen, *Dynamic Treewidth in Logarithmic Time*, arXiv:2504.02790v3, 2026 revision. [Primary text](https://arxiv.org/abs/2504.02790v3).
- **[R6]** Antoine Amarilli, Louis Jachiet and Charles Paperman, *Dynamic Membership for Regular Languages*, ICALP 2021. [Primary PDF](https://drops.dagstuhl.de/storage/00lipics/lipics-vol198-icalp2021/LIPIcs.ICALP.2021.116/LIPIcs.ICALP.2021.116.pdf). Theorem 2.5 recalls the general finite-monoid bound; the infix-query discussion confirms interval support.
- **[R7]** Project engine `cross_stage_composition`, README at commit 6d3746b. [Supplied finite design alternatives and scope](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6d3746b/tools/engines/cross_stage_composition/README.md).
- **[R8]** Project engine `portfolio_requirements`, README at commit 6d3746b. [Stable finite observation/action refinement and remaining implementation obligations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6d3746b/tools/engines/portfolio_requirements/README.md).
- **[R9]** Project Q22, *Synthesis of regular translations between word views is undecidable*, at commit 6d3746b. [Supplied effective-reader obstruction](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6d3746b/archive/docs/research/addressed/Q22.md).

## 11. Executed examples, checks and delivery

### Fresh Boolean input

`examples/fresh_graph.json` has nine named vertices A,…,I, all span-one and span-two edges, and optional span-three bits `(1,0,1,1,0,0)`. Its initial order is a chain. The actual detached transcript records:

| Current changes from the initial source | Later query | Result and native evidence |
|---|---|---|
| None | A→I | 1; A→C→F→H→I |
| Disable C | B→E | 1; B→D→E |
| Disable C and D | B→E | 0; native recurrence `(1,0,0,0)` on B,…,E |
| Restore C, keep D disabled | A→I | 1; A→C→F→H→I |
| Also disable E | C→F | 1; direct native edge C→F |
| Also disable A | A→I | 0 |

Thus the fresh run distinguishes a real zero optional edge after two deletions, restores an earlier disabled vertex from retained data, and supplies a real surviving shortcut after overlapping edits. The initial A→I query takes 18 Boolean arithmetic operations for its answer and 16 further arithmetic operations for route extraction in this explicit implementation; inspections and writes are separate fields in `transcripts/fresh_graph.json`.

### Fresh composed linear input

`examples/fresh_linear.json` concatenates the B=1 and B=2 versions of (13) at one named join coordinate. With enable bits a,b,c,d its external coefficient is

\[
 (1-a)(1-b)\,2(1-c)(1-d).
\]

The actual transcript includes:

| Disabled channels | Query | Coefficient |
|---|---|---:|
| None | input→join | 0 |
| a | input→join | 0 |
| a,b | input→join | 1 |
| a,b | input→output | 0 |
| a,b,c | input→output | 0 |
| a,b,c,d | input→output | 2 |
| b,c,d, after restoring a | input→output | 0 |
| b,c,d, after restoring a | a→output, a newly selected source endpoint | 1 |

When all four channels are disabled, the full native recurrence trace is `(1,0,0,1,0,0,2)`. The certificate checks the whole coefficient calculation. The named join participates in both factors; the record is not a table of preselected independent answers.

### Changed structural assumption

A new source adds edge A→E, of span four, while still declaring width three. The producer rejects it with `edge 0->4 exceeds declared width 3`. A new width-four construction accepts it. After disabling B,C,D, query A→E is 0 in the original source and 1 in the revised source, with native path `[0,4]`. `transcripts/changed_assumption.json` records the rejection and the charged rebuild. The old detached device does not claim to infer the newly supplied coefficient.

The independent basis-change control also records the three values 2, 1 and 2 for the original channel, the wrongly renumbered coordinate and the transported projector, respectively.

### Reproducible verification

Run `python3 run_all.py` in this directory. It needs Python 3.10+ and Node.js 18+, with no third-party packages. It performs native-correspondence checks during construction, then replays each requested workload against the retained artifact alone. `checker.py --workload` binds the requested operation order, endpoints and evidence flags; downgrading an evidence request is rejected.

The completed run produced these results:

| Check | Executed result |
|---|---:|
| Two-hub matrices, n=2 | All 16 |
| Five-vertex DAGs reduced to native cover edges | All 1,024 |
| Cover-graph deletion states | 32,768 |
| Cover-graph native routes checked | 16,109 |
| F₂ factorization matrices | 650 |
| Growing-band control sources, N=7 and N=8 | 48 |
| Growing-band double-failure bit queries | 224 |
| Independent producer sources | 107 |
| Sequential producer updates | 1,531 |
| Independent producer endpoint queries | 32,010 |
| Stored cards checked against native interval products | 8,063 |
| Field matrix differences checked to have rank at most one | 762 |
| Corrupted semantic/structural certificates rejected | 41 |
| JavaScript endpoint queries | 5,100 |
| JavaScript evidence checks | 2,859 |
| Exact Python/JavaScript fresh-operation record agreements | 28 |

A simulated DOM edit changed exactly four Boolean cards/36 cells, or three field cards/27 cells, using one direct interval-index lookup per changed card. No unaffected matrix cells were written and neither edit rebuilt the full diagram. The JavaScript verifier executes the actual inline program and its simulated DOM events; this is not a claim of pixel-rendering verification. `diagram.html` is 39,602 UTF-8 bytes in this run, including both prepared examples, program and styles. Its visible matrices and retained coefficient table are inspectable; endpoints and permitted gates remain selectable after construction.

The independent checker validates meanings, source correspondence when supplied, workload compliance, native evidence and snapshot consistency. Counter validation checks types, nonnegativity, the query/evidence split and zero declared subsequent source reads. It does not derive every scalar operation count from a transcript. The loop instrumentation, separate JavaScript agreement and the preceding proofs support the resource bounds; consistent inflation of a counter is explicitly accepted as outside semantic verification. Parsing, hashing, exporting a full snapshot and initial display construction are charged separately from online edits/queries.

### Measured growth in the declared operation model

The following reproducible counts use w=3, a deepest-leaf change and a later interval query omitting the first and last tree leaves. They count additions/ORs plus multiplications/ANDs, with no evidence request. Scalar inspections/writes and construction counts are separately available in `transcripts/growth.json`.

| N | Native edge coefficients in a complete pass | Boolean edit + query arithmetic | F₃ edit + query arithmetic | Retained coefficient + summary scalars |
|---:|---:|---:|---:|---:|
| 17 | 45 | 327 | 274 | 330 |
| 65 | 189 | 507 | 418 | 1,338 |
| 257 | 765 | 687 | 562 | 5,370 |
| 1,025 | 3,069 | 867 | 706 | 21,498 |
| 4,097 | 12,285 | 1,047 | 850 | 86,010 |

These are abstract-operation counts, not wall-clock benchmarks; the columns measure different resources and are labelled accordingly. The asymptotic comparisons in Section 7 follow from the proved formulas, not from fitting these measurements.

### Requirement closure

| Request obligation | Resolution |
|---|---|
| Declare inspections, mark changes and inference costs before the examples | Section 1 |
| Derive a detached recipient operation for unbounded native inputs | Sections 4–5 and `producer.py` |
| Choose interventions and endpoints after construction | Equation (10), arbitrary workload input, offline HTML controls |
| Preserve every allowed sequence | Lemma 3 and induction over assignments |
| Separate answers from native evidence | Section 6 and independent certificate checker |
| Exhibit indistinguishable sources and attain repairs | Sections 2–3 and the n²/N−3 information bounds |
| Include a view that already suffices | Cover-edge source, Section 3.2 |
| Include low-rank and linear/basis controls | Sections 3.1 and 3.3 |
| Require overlapping or composed interactions beyond singleton checks | Sections 7.1–7.2 |
| Beat full revised-picture materialization and complete rescanning on a growing regime | Section 7.3, with evidence/output separated |
| Compare applicable symbolic methods without claiming an unsupported advantage | Section 9 |
| Producer, independent checker, inspectable diagrams, fresh and changed-assumption transcripts | This section, the README and delivered executable files |

All requested construction and verification obligations are discharged for the stated class and recipient contracts. The source grammar, intervention universe, endpoint convention, evidence type, display-materialization choice and bandwidth promise are explicit parts of that result.
