# Q185 — Discovering what to transfer, then constructing the target figure

## Result

The request is resolved by one executed, bounded design procedure. Its donor is a diagram of journeys along directed roads. Its first target is finite propositional deduction. Changing the target laws to token consumption produces a different figure from the same rule incidences. A further target forces a numeric mark in place of a presence mark. Changing the donor law while holding its original drawing and the target fixed changes what a target arrow denotes.

The discovered account is this: **following successive arrows is warranted only when the information denoted by their common endpoint is sufficient to compose the corresponding native operations.** A fact name does not supply that information for a rule requiring several premises, or for operations that consume premises. The procedure therefore constructs points denoting equivalence classes of native state vectors, chooses the coordinates needed to distinguish their permitted continuations, and synthesizes an arrow relation compatible with the donor reading.

This is a candidate method for invention within explicit resources. It does not claim universal analogy detection, an optimum layout, a new reachability theorem, or an experimentally established advantage for human readers. The method actually performs the consequential searches; it does not ask a designer to supply the missing correspondence or finish the drawing.

The complete executable construction is [design.py](design.py). The native inputs are [inputs.json](inputs.json); the full search and rejection record is [evidence.json](generated/evidence.json). Every successful target figure below is produced by the same renderer from the selected semantics. The native laws, source-expression equivalences, and exported graphical readings have separate checks described in Section 10.

## 1. Information available before design

### 1.1 Donor subject and artifact

The donor subject is finite directed movement. There are named towns and permitted single moves between them. A point in the donor denotes one town; an arrow denotes one permitted move in the direction of its arrowhead. The worked drawing has towns `S,A,B` and arrows

\[
S\longrightarrow A,\qquad A\longrightarrow B,\qquad S\longrightarrow B.
\]

The supplied worked reading is: a legal journey from `S` can finish at `B`. The direct arrow certifies that reading.

![Donor artifact and the first derived probe](generated/donor.png)

The learner may submit a finite map and a start/destination pair to an exact native journey oracle. The permitted probe pool consists of every loopless directed map with at most three towns, plus the directed chains on four and five towns. It may change the start and destination, remove a road, or use one of those additional maps. The oracle executes the native journey law; it does not return a proposed analogy or drawing rule.

In the ordinary run, the native law permits any finite number of moves. In the matched intervention, it permits at most one move. Both permit an empty journey. The implementations of these laws are provided for reproducibility. Only their query answers affect the learner's candidate filtering; the search does not branch on the law's name or directly translate its move allowance into an answer expression.

The original drawing is transitively closed. Consequently **all endpoint answers on that original drawing**, not just the worked `S,B` answer, agree under the two laws. A new question about the unchanged original graph cannot distinguish them. Removing `S→B` can.

### 1.2 First target subject and native question

The first target is finite propositional deduction with persistent facts `a,b,c,d`. A native state is a Boolean vector

\[
x=(a,b,c,d)\in\{0,1\}^{4}.
\]

Initially `a,b` hold. The native rules are

\[
r:a\Rightarrow c,\qquad s:a\land b\Rightarrow d.
\]

A rule with input vector \(p\) and output vector \(q\) is applicable when \(x\ge p\), coordinate by coordinate. Its result is

\[
x'=\max(x,q).
\]

The question is whether some finite deduction reaches **one state in which both `c` and `d` hold**. No target points, arrows, regions, mark dictionary, or layout are supplied.

### 1.3 Independently changed target laws

The second packet keeps the same field names, initial vector, rule names, input/output vectors, and joint question. Its subject is finite token rewriting. Native states are nonnegative integer multiplicities, and an applicable rule acts by

\[
x'=x-p+q.
\]

Thus `r` consumes one `a`, and `s` consumes one `a` and one `b`. The packet gives this arithmetic law, not an instruction to draw a fork.

The third packet has three token species, initial state `(1,0,0)`, rules

\[
r:a\longrightarrow 2b,\qquad s:b\longrightarrow c,
\]

and the question whether `b` and `c` can be available simultaneously. It provides no instruction to retain a counter for `b`.

These are separately specified mathematical packets passed to unchanged synthesis code. This is an interface-level withholding test: no target identity is consulted when choosing a chart, relation, or layout. It is not a claim that an external experimenter preregistered a statistically independent benchmark.

### 1.4 General resources and their limits

The supplied resources are:

- Exact finite arithmetic, relation evaluation, finite enumeration, and native rule application.
- A compositional relation-expression grammar, defined in Section 2.
- An atomic-incidence interpretation to test, and a family of unknown observation tuples to synthesize on native state records. For each coordinate, the tuple may omit it, test whether it is positive, or retain its integer value.
- A generic drawing compiler for labelled points and directed curves, numeric or Boolean slots, and words of native action names.
- A generic layout rule using native action depth and lexicographic order, with no coordinates supplied by the target packets.
- Exact access to vector labels, stroke endpoints, and arrowhead directions. No inference from an uncertain photograph or unsupported optical recognition is assumed.

The resources leave the donor expression, useful probes, observation tuple, retained coordinates, presence-versus-count choices, arrow relation, and native witnesses to the procedure. They are a substantive prior: after testing atomic reuse, the procedure synthesizes within the tuple family, rather than selecting among all possible denotation families or visual media. In particular, finite iteration and the ability to draw an arrow are supplied computational and graphical resources; the method does not claim to invent either primitive.

The chart contract is deliberately uniform over every state in a proved finite native domain, although each displayed page starts from one specified state. A point must permit the same labelled continuations from every native state it denotes. Minimality claims below concern that contract and the admitted coordinate grammar, not every possible diagram for one yes/no question.

The target pages are limited to twelve distinct points. The supplied runs use four, three, four, and four. Their vector glyphs have at most four slots, with values from `0,1,2`. Their actual exported layouts were inspected. The implementation's fallback layout is not a theorem about readability for arbitrary graphs.

## 2. Deriving an account of the donor

### 2.1 Generate explanations compositionally

Let `R` denote the relation measured from the donor's arrow endpoints. The generator uses the grammar

\[
e ::= R\mid I\mid\operatorname{rev}(e)\mid(e\cup e)
\mid(e;e)\mid\operatorname{star}(e).
\]

Here `I` is identity, `rev` is converse, `;` is relational composition, and `star` is finite reflexive iteration. Expression size is the number of syntax-tree nodes. The implemented bound is five. Union arguments are ordered solely to avoid generating both syntactic orders of the same union.

This generates **299 expressions**. It is not a stored menu containing a completed “transfer a reachability theorem” program. It generates competing accounts such as identity, an immediate arrow, two composed arrows, reversal, one move or no move, unrestricted directed travel, and undirected connectivity.

Exactly **139 expressions** fit the supplied worked answer. At each subsequent round, the procedure asks a permitted query whose two predicted outcomes divide the surviving expressions as evenly as possible; ties prefer the smaller query and then a fixed lexical order. This is an explicit query-selection rule, not a request for a human to invent the distinguishing example.

### 2.2 Actual ordinary-donor trace

| Generated query | Native answer | Candidate count before → after |
|---|---:|---:|
| Remove the shortcut; ask whether `0` reaches `2` along `0→1→2` | True | 139 → 73 |
| One isolated town; ask whether it can finish where it starts | True | 73 → 54 |
| One arrow `0→1`; ask whether `0` reaches `1` | True | 54 → 51 |
| That same arrow; ask whether `1` reaches `0` | False | 51 → 49 |

The shortest surviving expression is `star(R)`. No further permitted query distinguishes the remaining 49 syntax trees.

Finite probing alone would not establish their equality on untested maps. The separate [source-equivalence checker](source_equivalence.py) supplies that missing argument. It translates each surviving expression into an epsilon automaton over a forward-step letter and a backward-step letter. It then constructs and checks a finite, transition-closed relation with a reference automaton for all finite forward words. Equal acceptance and closure under both letters prove equality for every word by induction on word length. Structural induction on the expression connects its accepted language with its relational denotation. Therefore **all 49 survivors denote \(R^*\) for every relation on every set**, including infinite sets. The complete finite certificates are in [source_equivalence.json](generated/source_equivalence.json).

The method preserves the syntax alternatives. It has established a common warranted reading, not the donor author's private reasoning process. A “walk” explanation and a “simple path” explanation also warrant the same endpoint reading: deleting the segment between repeated visits converts a finite walk into a simple path with the same endpoints.

### 2.3 What has been learned

For the ordinary source law, a drawn sequence

\[
v_0\to v_1\to\cdots\to v_k
\]

certifies the corresponding native journey. Induction on `k` proves this: the current town at the end of one move is the town required to begin the next. Conversely, every native journey gives such a sequence. The empty journey supplies reflexivity.

The transferable requirement is composability at the point where successive arrows meet. The particular correspondence “one point = one atomic target fact” has not been justified. That proposed correspondence is tested next.

## 3. A failed correspondence and the information it loses

### 3.1 Literal atomic reuse

Give every fact name or token species its own point. Replace a rule by an arrow from each input name to each output name. For the two four-field targets, this produces exactly the same drawing:

![The atomic incidence drawing cannot distinguish the two native laws](generated/failed_atomic.png)

Even the rule labels and the fact that the two `s` incidences belong to one rule agree. Changing labels or positions cannot insert the missing update law or distinguish individual attainment from joint attainment.

Let the available reduct record:

1. the field names;
2. initial presence;
3. every named rule's full input/output vectors;
4. for each individual field, whether it is attainable from the initial state.

The persistent and consuming targets have identical values of this reduct. All four fields are individually attainable in both: `a,b` initially, `c` after `r`, and `d` after `s`. Their requested joint answers nevertheless differ. Sections 5.1 and 5.2 give the native derivations and obstruction.

The implementation also tests every consistent renaming of the atomic interpretation. These permutations are isomorphic renamings of one interpretation, not independent unrestricted analogy hypotheses. Their rejection establishes that renaming cannot repair this particular loss of meaning. It says nothing against a dictionary defined on newly constructed state signatures.

### 3.2 Why adding ordinary fact vertices is insufficient for conjunction

There is a structural obstruction independent of the chosen drawing. Fix any directed graph, including any fixed auxiliary vertices. Let each initially available fact contribute a start vertex, and let the reader infer a conclusion by existence of a directed path from one of those starts. Then

\[
\operatorname{Reach}(I\cup J)
=\operatorname{Reach}(I)\cup\operatorname{Reach}(J).
\]

Proof: a path starts at one vertex. A start in `I∪J` belongs to `I` or `J`; conversely a path from either set is a path from their union. Fixed additional start vertices can be included on both sides without changing the argument.

Now consider just the native rule `a∧b⇒d`. It produces `d` from `{a,b}`, but not from `{a}` or `{b}`. Therefore its consequence operation violates the displayed equation. No arrangement of ordinary fact vertices with that initialization convention and that existential-path reading can express this conjunction faithfully.

The procedure must change either the reader—such as introducing an all-premises junction—or the denotation of a point. The tuple search implements the latter repair. A point will describe several coordinates jointly. This is the substantive change in mark meaning; it is not a new name for an old fact vertex. The tuple repair family is supplied as a resource; the particular observation map and arrow semantics are discovered within it.

## 4. The same design procedure for all target packets

### Step 1: derive a finite native domain

Four Boolean coordinates give sixteen native states for the persistent target.

For a natural-number rewriting packet, the procedure searches positive integer weight vectors with entries at most three. It requires

\[
w\cdot(q_r-p_r)\le0
\quad\text{for every rule }r.
\]

If it finds such a vector, it uses the proved invariant

\[
X=\{x\in\mathbb N^n:w\cdot x\le w\cdot x_0\}.
\]

Strict positivity makes this set finite. The update law proves invariance directly. The program checks every enabled successor against the domain as well.

For the consuming target, the selected weight is `(1,1,1,1)`, the bound is two, and the domain has fifteen states. For the multiplicity target, the selected weight is `(2,1,1)`, the bound is two, and the domain has seven states. The inequalities for the latter are `2w_b≤w_a` and `w_c≤w_b`; `(2,1,1)` satisfies both with equality.

A page-size cutoff is never used as a substitute for this invariant. If the admitted weight search fails, the procedure does not certify unreachability by truncating an unbounded search.

### Step 2: generate point denotations

For every coordinate, enumerate `omit`, `positive`, and `exact`. The resulting observation map is

\[
\phi:X\longrightarrow Y,
\]

where `Y` is its image. A drawn point labelled `y` denotes precisely the fibre

\[
\phi^{-1}(y)=\{x\in X:\phi(x)=y\}.
\]

It need not denote one exact native state. This distinction is essential for the consuming and multiplicity outputs.

Let `G(x)` be the requested joint predicate, and let \(\delta_r\) be native application of rule `r`, restricted to applications that change the native state. Reject a candidate whenever two states with the same observation disagree about any of:

- the value of `G`;
- whether a strict action `r` is enabled;
- the observed successor under an enabled `r`.

Every rejection stores the two states, action if relevant, and conflicting results. Positive and exact readings coincide on Boolean coordinates. The enumeration quotients such extensionally identical coordinate tests and records the aliases, rather than claiming that evidence has distinguished them.

Among valid tuples, the cost order is number of retained coordinates, total coordinate-alphabet cost, and number of distinct tuples. Lexical order breaks any remaining presentational tie. Every equal-cost candidate is retained in the evidence record. This declared cost is not a claim about human aesthetic preference.

### Step 3: synthesize the arrow relation

The valid observation tuple induces a labelled native action relation on `Y`; write its unlabelled relation as `T`. The relation-expression generator is reused with `R` interpreted as `T`.

The target arrow relation `B` is unknown. For every candidate expression producing `B`, require both:

1. Every proposed arrow has a native action-word witness from every state denoted by its source point to a state denoted by its destination point.
2. For **every retained donor account** `e`, the reading `e(B)` agrees with native reachability to each destination fibre.

The second test is made for every native start in the domain, not just the displayed start. It compares reachability to fibres, not to arbitrary exact native destinations. The procedure does not assert that a noninjective observation preserves exact-state identity.

Identity pairs have no drawn arrow. The program therefore tests the donor accounts on the actual visible relation with diagonal pairs removed. It does not silently validate one relation and draw a different one.

The ordinary donor selects `B=T`. The changed donor in Section 8 selects `B=T*`. These are results of the same finite expression search. Every nontrivial macro arrow is labelled with a native action word, such as `r;s`, rather than the assertion “reachable.”

### Step 4: draw and read the selected interpretation

The compiler draws the selected tuples reachable from the declared start, the selected arrows between them, visible action words, the native rule data, and the interpretation of each slot. It derives positions from the native action graph. It prints the question, not the computed yes/no answer.

The SVG reader measures the visible tuple text, arrow endpoints attached to rectangles, arrowheads, and action labels. It obtains the coordinate interpretation from the visible slot headers. It does not read hidden graph IDs, a stored answer, or the synthesis ledger to recover the witness.

The reader's relation expression and the arrow interpretation are declared semantics, just as the donor's town and road meanings are declared semantics. They are selected by the procedure and supplied with the finished figure. The reader is not expected to infer a legend from arbitrary pixels.

## 5. Actual target figures and native readings

In these figures, `x?` denotes the truth value of `x>0`. A coordinate name without `?` denotes its exact integer value.

### 5.1 Persistent facts: a commuting square

![Generated persistent-fact diagram](generated/persistent.png)

The selected tuple is `(a?,b?,c?,d?)`. Because the native coordinates are Boolean, it determines the entire native state.

A reader may follow the upper route:

1. At `(1,1,0,0)`, both premises of `s` are true.
2. The `s` arrow ends at `(1,1,0,1)`: `d` has been added and `a,b` remain true.
3. At that point `r` is applicable. Its arrow ends at `(1,1,1,1)`.
4. The terminal tuple has both `c?=1` and `d?=1`.

Thus the observed arrows recover the native derivation `s;r`. The lower route recovers `r;s`. Direct substitution in `x'=max(x,q)` verifies every displayed update. The two routes visibly establish that the first rule's contribution remains available when the second is applied.

The reachable native states are exactly

\[
\{ab,abc,abd,abcd\},
\]

where `ab` abbreviates the Boolean vector `(1,1,0,0)`. Applying an already satisfied rule changes no state; deleting such an application does not alter the attainable endpoint. The figure omits these no-change applications explicitly.

### 5.2 Consumption: a fork with terminal alternatives

![Generated consuming-token diagram](generated/consuming.png)

The selected tuple is `(a,b?,c?,d?)`: it retains the exact count of `a`. The domain-wide reason is visible in a recorded counterexample to presence-only marks:

\[
a\xrightarrow{r}c,
\qquad
2a\xrightarrow{r}a+c.
\]

Both source states have the same presence vector, but their successor presence vectors differ. Therefore one presence-only source point would not determine the result of its `r` arrow under the uniform continuation contract.

For the stated initial vector, a reader obtains:

- Along `r`, `(1,1,0,0)` becomes `(0,1,1,0)`, namely `b+c`.
- Along `s`, `(1,1,0,0)` becomes a point with observation `(0,0,0,1)`. Replaying `s` from the known initial vector gives exactly one `d`.
- Both destination points have `a=0`. Both native rules require at least one `a`, so neither destination permits another action.
- Neither destination has both `c` and `d`.

This is a graphical impossibility proof, not an inference from an unexplained missing path. The exact reachable native set

\[
J=\{ab,bc,d\}
\]

includes the initial vector, is closed under every enabled rule, and is disjoint from the joint goal.

There is a second valid reading directly at the quotient level. Within the invariant domain, the displayed `d?=1` point denotes both `d` and `2d`. Both are terminal and fail the joint goal. Thus the union of the three displayed fibres is `\{ab,bc,d,2d\}`, also a closed set disjoint from the goal. The diagram does not claim that `d` and `2d` are equal. The action word from the exact initial vector distinguishes the actually reached state.

The full rule incidence drawing, initial presence, and all individual-attainability answers agree with Section 5.1. Their joint answers do not. The new diagram exposes the state change that the old atomic marks omitted.

### 5.3 Multiplicity: the method creates a count slot

![Generated multiplicity diagram](generated/multiplicity.png)

The selected tuple is `(a?,b,c?)`, with a numeric `b` coordinate. A presence-only candidate is rejected by the native states

\[
(0,1,0),\quad(0,2,0).
\]

They have the same presence observations, but applying `s` gives respectively

\[
(0,0,1),\quad(0,1,1).
\]

The first state cannot attain `b+c`; the second can. Within this two-state ambiguity, observing whether the original count of `b` is one or two supplies the missing information. The exact coordinate is an available observation, selected because the coarser observation failed.

On the generated figure, the reader follows

\[
(1,0,0)\xrightarrow{r}(0,2,0)
\xrightarrow{s}(0,1,1).
\]

The count `2` explains why one `b` remains when another is consumed to make `c`. This is native evidence for the joint goal. The further `s` arrow shows another legal step, but the reader may stop at the preceding point.

The last point's `c?=1` denotes the fibre `{c,2c}` in the seven-state domain. The actual word `r;s;s` reaches `2c`. Again, a point's quotient denotation is not asserted to be an exact native vector.

This run changes a mark's meaning from Boolean presence to a count. No special multiplicity renderer or target-specific annotation rule was supplied.

## 6. Structural warrant

### Theorem: exact deterministic charts

Let `X` be a finite native state set, `G:X→{0,1}` a goal predicate, and each \(\delta_r:X\rightharpoonup X\) a partial deterministic strict action. Let \(\phi:X\to Y\) be surjective onto its image. The following conditions are necessary and sufficient for a well-defined deterministic labelled quotient preserving each strict action and the goal:

\[
\phi(x)=\phi(x')\implies
\begin{cases}
G(x)=G(x'),\\
x\in\operatorname{dom}\delta_r\iff x'\in\operatorname{dom}\delta_r,\\
\phi(\delta_r(x))=\phi(\delta_r(x'))\quad\text{when enabled}.
\end{cases}
\]

**Sufficiency.** Give a point `y` the common goal value of its fibre. Draw its `r` transition when `r` is enabled at a state of that fibre; the second condition makes enabledness independent of the state chosen. Give it the successor \(\phi(\delta_r(x))\); the third condition makes that successor independent of the choice. Hence the quotient is well-defined.

Now start from any native `x₀` with observation `y₀`. For a displayed action word `r₁…rₖ`, inductively apply \(\delta_{r_i}\) to the currently recovered native state. Enabledness holds by the second condition, and its observation is the next drawn point by the third. The whole word lifts from every state in its source fibre. Conversely, every native action sequence projects to the quotient. The first condition preserves the terminal goal. Therefore native and quotient goal reachability agree.

**Necessity for the stated contract.** If goal values differ in one fibre, no single goal reading of that point is faithful. If enabledness differs, the same point would require both the presence and absence of its labelled outgoing transition. If projected successors differ, it would require two different results for one deterministic labelled action. Each violates the contract. This necessity claim does not cover other graphical languages or weaker goal-only abstractions.

### Macro arrows

The same induction proves that an arrow labelled by a finite action word lifts from every native state in its source fibre when that word is valid there and ends in its destination fibre. The implementation checks these witnesses directly for every state in each finite source fibre.

For a native start `x`, the destination observation `y` is reachable exactly when some finite native action word takes `x` into \(\phi^{-1}(y)\). This is the “all pairs” relation tested by synthesis. It is not exact-destination reachability between arbitrarily chosen members of two fibres.

### Negative readings

Let `J⊆X` be the union of the native states denoted by displayed points. If

\[
x_0\in J,\qquad
\delta_r(x)\in J\text{ whenever }x\in J\text{ and }r\text{ is enabled},
\qquad J\cap G^{-1}(1)=\varnothing,
\]

then the goal is unreachable. Induction on execution length keeps every reached state in `J`; the last condition excludes a successful endpoint. These are the checks used for the consuming figure.

### Finite existence and termination within the admitted setting

The observation using every exact coordinate is injective and passes the chart tests. For an ordinary donor account `R*`, choosing `B=T` is valid. For a one-move account `I∪R`, choosing `B=T*` is valid. Both expressions lie within the size bound. Native word witnesses exist for their nontrivial arrows by the definition of finite reachability.

The native domains, candidate expressions, probes, and coordinate choices are finite, so all searches terminate. Subject to a supported finite-domain proof and a readable page within the stated size limit, the supplied construction has a valid candidate. No claim is made that the admitted positive-weight search detects every finite rewriting system.

## 7. When the available observations do not determine a design

Hide the update formula while retaining the common reduct from Section 3. The candidate native laws are persistence and consumption. Those candidates require different joint answers, but every initially available observation agrees.

An observation-based method must return the same output on equal evidence. It therefore cannot give a universally correct decisive answer for these two candidates. More elaborate geometry cannot manufacture the missing law.

The implemented probe generator enumerates one available action followed by an observation of one coordinate. It selects:

> Starting from `a+b`, apply `r`. Is `a` still available?

The predictions differ:

| Native law | Successor after `r` | Observation of `a` | Figure enabled by that observation |
|---|---|---:|---|
| Persistence | `a+b+c` | 1 | The persistent square |
| Consumption | `b+c` | 0 | The consuming fork |

One Boolean answer distinguishes the two specified candidates. The executable recovery record retains precisely those laws agreeing with the answer and identifies the corresponding generated figure. A response is not claimed to eliminate unspecified laws outside this candidate family.

The conjunction/alternative-premise ambiguity supplies another elementary obstruction. A rule `a∧b⇒d` and two rules `a⇒d`, `b⇒d` have the same unlabelled premise-to-conclusion incidences. With only `a` supplied, their `d` answers differ. Testing that input distinguishes them. If full rule identity and the all-premises convention are available, this particular ambiguity is already resolved; the persistence/consumption ambiguity remains despite full rule identity.

When multiple donor explanations warrant the same drawing, no further observation is needed. Here the 49 retained ordinary explanations have a universal equivalence certificate, and the target search checks all of them. Choosing the shortest spelling is a presentation decision, not a claim that the evidence identifies a unique explanatory history.

## 8. Inspecting the donor's contribution

Keep the target packet, original donor towns, arrows, labels, and worked answer fixed. Change only the native donor law to an at-most-one-move pass.

The same learner again starts with 139 fitting expressions. Its three generated probes are:

| Query | Answer | Before → after |
|---|---:|---:|
| Two-edge chain, start to far endpoint | False | 139 → 66 |
| Two opposite arrows on two towns, start to itself | True | 66 → 25 |
| Directed three-cycle, from `0` to `2` | False | 25 → 19 |

The shortest survivor is `I∪R`. All 19 survivors are proved universally equivalent to that expression by the independent automaton certificates.

For the unchanged persistent target, `B=T` now fails: the start cannot reach the joint-goal point using at most one native-step arrow. The relation search selects `B=T*`. The resulting drawing adds a direct arrow whose label carries the native derivation `r;s`:

![Same native target under the changed donor account](generated/changed_donor.png)

A reader using the recovered one-move account follows **one displayed arrow**. Its visible word says to apply `r` and then `s`; replaying those two native rules gives `(1,1,1,1)`. It is not necessary to treat two displayed road steps as licensed by a one-move donor.

The exported-reader record measures this difference:

- Ordinary donor: two displayed arrows, native word `s;r`.
- One-move donor: one displayed arrow, native word `r;s`.

The input target and native answer are unchanged. The selected relation and visible proof organization change. This is a causal contribution of donor information to a consequential design choice, beyond changing a provenance label in a log.

The donor does not make the target conclusion true. It supplies the reader account and constrains the arrow granularity; target mathematics must still prove every action word valid.

## 9. Comparison with the requested alternatives

| Approach | What it is given or preserves | Result in this construction |
|---|---|---|
| Literal transfer | Atomic target names substituted for towns; premise/output incidences substituted for roads | Loses joint enabling, persistence, consumption, or multiplicity; the concrete counterexamples reject it. |
| Dictionary between existing marks | Existing mark denotations and incidences, with names aligned | Consistent renaming cannot repair the failed atomic semantics. There was no successful target drawing to align initially. |
| Instantiating a supplied graphical proof rule | A target graphical premise/conclusion language and its validity conditions | Would solve a different, easier input problem. Here the donor reader expression, target observation tuple, and arrow relation are outputs. General relation operations and the drawing compiler are still supplied resources. |
| Direct native solving | The native rule law and goal | Fully sufficient. It computes the same reachable native states and can draw the same action graph. |
| This procedure | Native packets, one donor artifact, legal probes, finite expression and observation grammars | Recovers an account, rejects a false mark correspondence, selects new point denotations and count slots, synthesizes arrows, renders them, and checks their exported readings. |

The exact boundary from the linked predecessors is explicit. [Q142](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/archive/docs/research/addressed/Q142.md) supplies the switch interpretation, five proof rules, and their mark/readout conventions. [Q158](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/archive/docs/research/addressed/Q158.md) recovers dictionaries under supplied interpretation laws and grounded probes. This construction supplies general relational resources but obtains the donor readout and the target point/arrow semantics by the recorded searches.

The direct solver remains an equal mathematical baseline. In fact, finite native computation is used to verify the candidate diagrams. No speedup, less preprocessing, or human-learning benefit follows. The demonstrated benefit of the analogy is narrower: it proposes a reusable reading operation and organizes the design choices around preserving that operation. The fixed-donor-pixels intervention establishes that this proposal affects the output.

The output is a labelled quotient graph, not a claim of historical novelty for the notation. The invention demonstrated here is the selection of what its points and arrows mean, and which native distinctions the visible glyphs must retain.

## 10. Inspectable checks and reproduction

### 10.1 Measured synthesis results

| Run | Native domain size | Coordinate tuples tested after alias removal | Valid tuples | Selected tuple | Visible points / arrows |
|---|---:|---:|---:|---|---:|
| Persistent | 16 | 16 | 1 | `(a?,b?,c?,d?)` | 4 / 4 |
| Consuming | 15 | 81 | 8 | `(a,b?,c?,d?)` | 3 / 2 |
| Multiplicity | 7 | 18 | 2 | `(a?,b,c?)` | 4 / 3 |
| Same persistent target, changed donor | 16 | 16 | 1 | `(a?,b?,c?,d?)` | 4 / 5 |

Each run searches the same 299 relation expressions. The first three choose `R`; the changed-donor run chooses `star(R)`. The evidence stores every failed chart with a witness and every failed relation with a conflicting reading or missing native word. These are finite run counts, not independent samples from a population of analogy tasks.

### 10.2 Independent native verification

[independent_checks.py](independent_checks.py) imports no synthesis code. It states the native transition laws directly and compares work-list closure with exhaustive native action-word execution through length `|X|−1`. That bound suffices for reachability because a shortest state path cannot repeat a state.

It verifies:

| Native packet | Reachable states | Strict arrows | Legal strict-action words within the tested bound | Joint goal |
|---|---|---:|---|---|
| Persistent | `ab,abc,abd,abcd` | 4 | empty, `r,s,rs,sr` | `rs` or `sr` |
| Consuming | `ab,bc,d` | 2 | empty, `r,s` | None |
| Multiplicity | `a,bb,bc,cc` | 3 | empty, `r,rs,rss` | `rs` |

The script examines 98,429 action words across exactly these three native packets; most are illegal. This count is not 98,429 independent target instances. It also checks the equal atomic reduct, equal individual-attainability answers, different joint answer, and the separating observations. Its complete output is [independent_checks.json](independent_checks.json).

### 10.3 Universal donor-expression verification

[source_equivalence.py](source_equivalence.py) uses a separate expression parser and automaton compiler, not the finite relation evaluator in the synthesizer. A certificate pairs each determinized expression-automaton state with a reference state, agrees on acceptance, includes the initial pair, and is closed under both letters. A separate certificate checker verifies those properties. Induction gives equivalence on every finite word and hence on every binary relation.

This establishes the universal equivalence of all 49 ordinary survivors and all 19 changed-donor survivors. It does not extrapolate that result from the finite probe table.

### 10.4 Exported graphical evidence

[check_export.py](check_export.py) calls no synthesis or rendering function. It checks the input and engine hashes, reads all four SVG exports, and recovers their native words or the closed-set obstruction. The decoder reads visible tuple text, geometric attachment of paths to rectangles, arrowheads, and action-word labels. It verifies the complete selected relation and replays each displayed word from every native state in its source fibre.

Four targeted corruptions are rejected:

1. Removing an arrow violates completeness of the selected relation.
2. Removing a terminal point and its incident arrow from the consuming figure violates successor closure.
3. Changing the visible START tuple violates its binding to the native initial vector.
4. Removing an arrowhead violates the directional reading convention.

The original exports remain unchanged. Results are in [export_checks.json](generated/export_checks.json). These checks do not certify an arbitrary hostile SVG stylesheet or universal perceptual readability. They validate the declared vector-glyph interface and the delivered figures.

### 10.5 Run the complete construction

From the extracted package directory, run:

```bash
python3 design.py
python3 illustrations.py
python3 independent_checks.py > independent_checks.json
python3 source_equivalence.py
python3 check_export.py
```

Core synthesis, SVG generation, native verification, and all certificate checks use Python's standard library. PNG previews use Matplotlib when installed; the SVG figures and proofs do not depend on it. All code is complete. No target correspondence, layout, or proof step is left for the reader to implement.

## 11. Closure of the requested issues

| Requested issue | Resolution |
|---|---|
| Specify donor and target without supplying the connection | Native packets and explicit observation/grammar boundary in Sections 1–2. |
| Derive why the donor works | Generated expression search, native journey induction, and universal equivalence certificates. |
| Identify the false apparent correspondence | Atomic fact vertices fail the union-preservation theorem and the concrete native tests. |
| Construct the changed target figure | One generic compiler produces the square, fork, numeric-slot chain, and macro-arrow variant. |
| Recover native evidence from observable features | Explicit reader transcripts and SVG decoding with native action replay or closed-set verification. |
| Run the same procedure with a withheld connection | Separately specified consumption and multiplicity laws pass through unchanged synthesis and rendering. |
| Preserve competing explanations | All surviving syntax accounts are retained; universal semantic equivalence justifies proceeding. |
| Resolve consequential missing observations | Equal coarse evidence with conflicting joint answers; generated post-`r` observation selects the lawful figure. |
| Show what the donor contributes | Fixed original donor pixels plus changed journey law changes selected target arrows and the permitted graphical reading. |
| Compare literal, dictionary, supplied-rule, and direct methods | Section 9 identifies their distinct input assumptions and the direct solver's equal mathematical power. |
| Supply inspectable transfer evidence | Native inputs, complete code, rejection ledger, SVG/PNG figures, universal source certificates, and export checks. |

The remaining bounds are stated properties of the delivered method, not uncompleted design steps: its expression language, native domain proofs, observation grammar, and readable-display contract delimit what it claims.
