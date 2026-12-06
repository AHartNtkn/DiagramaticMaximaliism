# Q199 — General constructive theory of diagram invention

## 1. The general result and its boundary

The missing coverage result is a **relatively complete calculus of diagram construction**, together with a mechanically checkable discovery procedure. It applies to arbitrary finite executable constructions over independently specified native and reader semantics; it does not select a catalogue of charts. Native situations, question families, auxiliary mathematics, and parameter values may be infinite.

The word *relative* has a precise role. A native lemma must be proved from the supplied mathematics, obtained as lawful source evidence, or stated as an unresolved condition. A reader operation must have an independently warranted meaning and cost. A preference must be declared by the interested person. The procedure does not obtain any of these by asking someone to recognize a winning picture. The mathematical results below give both the obligations to discharge and a coverage proof for the construction rules and certified search.

This resolves the general account at the constructive boundary allowed in Q199: applications require native mathematical facts, independently warranted access and reader facts, and declared purposes. It does not promise a total theorem prover or discovery within every arbitrary budget. Those stronger promises are not assumptions of Q199. An unsuccessful search remains unsuccessful work; it is never converted into a proof of impossibility. The exact bounds in Section 5 explain why a short useful completed diagram can nevertheless require expensive discovery.

The earlier report gave exact finite synthesis, native proof obligations, and three independent native trials. Its final verdict treated lack of a uniformly affordable exhaustive selector as a residual obstacle to the broader theory. The extension here supplies the missing nonfinite derivation and discovery account and distinguishes that stronger selector from the relative constructive account the request permits. The earlier trials and their failures remain part of the record; their costs have not been retroactively repaired.

### Quantifiers

Independently fix:

\[
I=(S,W,A,Q,Y,G,M,R,B,D,\preceq).
\]

Here `S` specifies native semantics; `W` ranges over legal native situations or trajectories; `A` specifies lawful source actions, reports, role permissions, timing, and costs; `Q` specifies permitted question histories; `Y` specifies native outputs; `G` accepts or rejects the **complete** native response history. `M` specifies rendering and implementation; `R` specifies reader observations and operations; `B` gives implementation, transmission, teaching, reading, retrieval, and output budgets; `D` gives discovery expenditure; and `≼` gives the comparison criterion. A budget may be a stated function of input length. It is not chosen after seeing what makes a proposed design succeed.

For **every** such remit admitting faithful finite operational descriptions, expressible finite execution histories, and a declared finite per-run transition bound or an expressible well-founded progress argument:

1. A finite candidate constructor, renderer, convention, and reader program can be translated into the explicit obligations below. Discharging them proves the promised complete native use and its stated costs.
2. Every semantically correct candidate satisfying the specified role, observation, termination, and cost requirements has assertions satisfying those obligations. If the accepted sound evidence system proves them, the candidate has a derivation in the calculus.
3. With a decidable sound checker for finite derivations, one fixed fair search discovers every finitely certified construction. Its work has the explicit competitor-relative bound below. It does not require the intended visual interpretation in advance.
4. A same-access native construction/response protocol can be compiled into a labeled diagram or symbolic procedure when the independently specified reader can execute the labeled instructions, primitive calculations, working-store operations, and native outputs. Its actual extra costs are charged. This is a constructive fallback, not a promise to preserve the costs of a specialized diagram.

The theorem does not assert that every true native sentence has an obtainable proof. When a proof is missing, its native statement remains a condition. It does not assert that a mathematical model describes an unobserved human population. If that empirical premise is missing, the result concerns the specified formal reader or the observed recipients. These qualifications state what evidence is needed; they do not introduce a new diagram-specific principle.

### How the inputs are obtained

| Input | Contribution obtained from the brief or independently acquired evidence |
|---|---|
| Native semantics and equality | Original definitions, laws, supplied specimen, and a proof of any translation used |
| Legal variation and histories | The source's quantifiers and available records; a history cannot be reconstructed from its endpoint without further evidence |
| Source access | Actual permitted inspection/intervention operations, who receives their reports, and their costs |
| Native task | The stated requested output; otherwise concrete native alternatives and a recorded purpose declaration |
| Joint acceptance | Exact requirements on all witnesses, their identity, and relationships between successive answers |
| Rendering and reading | Actual visible marks, permitted device actions, and formally specified or independently observed reading operations |
| Resources and comparison | The user's remit, device restrictions, workload, and declared preferences; unknown costs remain unknown |
| Native auxiliary mathematics | Derived definitions, equations, algorithms, invariants, or certificates, with their acquisition and proof costs |

The source alone cannot determine which consequence a person values. That fact does not justify choosing a convenient purpose silently. Unresolved purposes are retained as separate native acceptance conditions until a common warranted policy is proved or a native-purpose clarification distinguishes them.

A native definition and its existence proof are not automatically executable operations. When construction or reading uses a choice of a witness, a quotient representative, a coordinate, or an auxiliary function, its executable selection procedure, role permissions, and cost must be justified. A nonconstructive existence proof can support an explicitly semantic or conditional conclusion; it cannot discharge the executable construction obligation. This distinction also applies to infinite families and to a formula describing every witness: returning a finite exact parametrization is a different output contract from enumerating its infinitely many values.

## 2. Working method: derive the proposal before selecting its interpretation

The frozen working procedure in `method_v2.md` implements the following derivation.

**Specify the complete native result.** Distinguish actual history from possible history, one witness from every witness, a set from a selected member, exact equality from approximation, and independent results from results tied to one witness. Specify when a query arrives and what each role can inspect at that time. For a fixed specimen, preparation is still work; precomputed answers in a legend or convention are transmitted advice and are charged.

**Derive a native reasoning step.** Expand the supplied operations, solve their equations, compare outputs, or introduce a defined intermediate quantity. A new definition is permitted whenever its relation to the source is justified. There is no finite list of permissible invariants. Useful prompts include what information a repeated calculation uses, which legal inputs it identifies, and which witness it must retain. These prompts guide work; exhaustive coverage comes from the calculus and certified search, not from claiming the prompts enumerate all mathematical ingenuity.

**Work backward from an independently available reading operation.** For a single-question subobligation, write `G_q(w,y)` for acceptance of native answer `y` to question `q`. Suppose a rendered state `d` produces an allowed observation `r` through `O_q(d,r)`, and a proposed decoding maps `r` to native output `j_q(r)`. Substitution produces the construction obligation

\[
\forall w,d,q,r:\quad
Legal(w,q)\land Build(w,d)\land O_q(d,r)
\Longrightarrow G_q(w,j_q(r)). \tag{1}
\]

Here `Build` cannot use a future unannounced question. If the remit supplies the question before construction, state that different timing explicitly. Pointwise acceptance `G_q` does not replace the full joint-history predicate `G(w,h)`. For several reading operations, first compose their transition relations or compute the corresponding weakest precondition. The result is an equation or predicate on native quantities and proposed mark parameters. Solving it gives a proposal. This can begin either with a native calculation that should become easier to read or with an inexpensive reader operation whose exact semantics suggest a solvable native factorization.

For example, a one-dimensional coordinate proposal for a finite partially ordered set demands

\[
x\le y\iff u(x)\le u(y).
\]

Two incomparable elements refute this requirement because real coordinates are comparable. Rearranging the same scalar coordinates cannot repair it. A directed graph of cover relations supports a different reading: directed reachability. Transitivity proves soundness; finite interval descent proves every strict comparison has a path of cover relations. A second repair defines `v(x)_z=1` iff `z≤x` and reads coordinatewise order. Transitivity proves the forward implication; the coordinate `z=x` proves the converse. The two repairs have different storage and reading costs. For an infinite order, infinitely many coordinates are not silently made available on a finite display.

**Reject insufficient native information before polishing geometry.** Let `e(w)` be everything a proposal retains, and let `A(w)` be the set of acceptable complete response policies. A selector using only `e` is possible only if

\[
\bigcap_{w:e(w)=z}A(w)\ne\varnothing
\quad\text{for every realized }z. \tag{2}
\]

For a finite effectively presented collection of realized evidence values, with explicit finite policy sets for their native cases, this is also sufficient by computing each intersection and selecting a member. A general infinite executable selection requires an effective selector with justified access and cost; finiteness of each separate class does not supply one. A set-theoretic choice premise can establish semantic existence, but supplies neither executable code nor its resource bound. For single-valued answers, (2) is the familiar factorization condition `f=h∘e`. For witness sets, pairwise tests are insufficient: `{r,b}`, `{b,g}`, and `{r,g}` overlap pairwise but have no common member. For joint outputs, two cases allowing respectively `{(0,0),(1,1)}` and `{(0,1),(1,0)}` have compatible marginal answers and incompatible joint answers.

A failed intersection cannot be repaired by rearranging marks computed only from the same `e`. Retain a further native distinction, obtain lawful evidence, change the operation or auxiliary construction, or return an explicitly qualified result. If information is sufficient but reading is too expensive, change the realization, reader algorithm, or division into views. The failure determines what must change.

**Compare, freeze, and hand off.** Compare against direct native reasoning and a strong prepared reference with the same access and timing. Remove the claimed geometry while retaining its native information and record what changes. Test an inference invited by the picture but not licensed by its warrant. Freeze the figure and conventions before hidden questions. A fresh recipient must use the delivered marks and return native answers. Software-agent observations do not establish human learning or noticing.

## 3. The derivation calculus and coverage proof

An operational state records the legal native state, evidence separately available to each role, rendered marks, reader memory, question/answer history, and resource counters. Merely appearing in the semantic state does not make private source information available to a program. A token referring to a native entity is decoded using its declared denotation; a token is not assumed identical to that entity.

At each finite program location `l`, supply an assertion `I_l(w,s)`. The obligations are:

| Obligation | Exact requirement |
|---|---|
| Initialization | Every admitted initial situation and query history satisfies its initial assertion |
| Transition | `I_l(w,s) ∧ T_l,l′(s,s′) ⇒ I_l′(w,s′)` for every permitted transition, using the original native and reader laws |
| Actual mark readback | Each reader report comes from an allowed observation of rendered marks; hidden record identifiers and unavailable producer state are excluded |
| Progress | The selected controlled action is legal; every permitted uncontrolled successor satisfies the progress condition; required source responses have the stated availability guarantee |
| Joint acceptance | At successful termination, `I_l(w,s) ⇒ G(w,History(s))` for the whole response history |
| Cost | Exact counters and declared bounds cover construction, advice, teaching, retrieval, reading, and output |
| Scope | Initial states quantify over every promised native case, allowed query history, and still-admissible purpose |

Under a finite transition bound `B_steps(w,q)`, every actual transition increments a counter. Every reachable nonterminal state must have positive remaining credit. `B_steps−steps` then proves progress; a decreasing timeout counter alone would not prove successful completion. With a general well-founded ranking proof, every permitted successor must decrease the rank. An existentially available good transition is insufficient when the environment can choose another.

**Soundness.** Initialization gives the first assertion. Induction using the transition obligations establishes the assertion after every actual step. Mark observations and source effects obey their explicit semantics. Progress excludes infinite required execution, deadlock, and unaccepted timeout under the stated premises. Joint acceptance proves the complete native result at termination, and the cost invariant gives its bounds. Scope supplies the universal range. This proves the guarantee for all admitted runs, not only tested cases.

**Relative completeness.** Take any finite executable protocol satisfying the independently fixed remit, including its declared finite per-run transition bound or an expressible well-founded progress argument. Instrument it with its exact finite history and counters. At location `l`, define `I_l(w,s)` to mean that a legal finite execution from an admitted initial state reaches `(l,s)` with those histories and counters. Finite execution histories and the required progress assertions are expressible in the chosen assertion language by hypothesis. The zero-step history proves initialization; appending a legal transition proves preservation. Permissions and actual observations are stated in that transition relation. Correctness and cost hypotheses imply the corresponding terminal obligations; the finite step bound gives the counter rank, or the supplied expressible progress argument gives its rank. Thus these assertions exist. Whenever the accepted native and reader evidence proves them, there is a finite derivation in the calculus. Bare termination of an arbitrary infinitely branching protocol is not asserted to supply an expressible natural-number rank.

The reachable-history assertion is a completeness proof, not an efficient invariant-discovery tactic. Finding a smaller invariant is native mathematical work. A new invariant is admissible without changing the proof rules when its statement and proof do not depend on a reader's impression of the final picture.

This accounts for every finite executable interpretation in the specified model: a proposed new design ultimately changes source actions, marks, reader actions, or their warrant. The first three have operational descriptions; the last supplies proofs of the same obligations. The model must be independently faithful to the claimed medium and reader. Arbitrarily declaring "notice the right answer" a primitive would invalidate the reduction.

### Reusable diagrams and indefinite service

Completion of a design does not require shutdown of a reusable diagram. The preceding termination theorem applies to construction and to each admitted finite answering episode. A service may then wait for another question. Its finite program can support an unbounded number of such episodes.

For this contract, require a terminating construction that establishes a service invariant, a progress proof for each pending admitted question under the declared source and scheduling assumptions, and preservation of the joint-use requirement after every finite completed response history. The same chosen witness, retained evidence, and cross-view consistency obligations belong to that history. Waiting in the absence of a pending question is permitted quiescence. Costs are bounded per question, per history prefix, or by an explicit function of workload. A finite total service budget cannot silently pay for arbitrarily many questions having a positive minimum cost.

The proof is induction over episodes. Construction establishes the invariant; the episode's transition and progress proofs produce a permitted next answer; its terminal obligation establishes the invariant and joint acceptance for the extended history. Hence every admitted finite prefix satisfies its contract. Exact reachable-history assertions give the same relative-completeness construction, provided the required episode progress and cost assertions are expressible and have accepted proofs.

A requirement on genuinely infinite traces is different. State its native trace predicate, any source responsiveness or fairness assumptions, and its accepted liveness or quantitative proof explicitly. Prefix safety alone does not prove eventual response or another infinite-trace property. A finite certificate of such a proof is eligible for the same certified search, but expressibility of finite histories alone is not asserted to prove every true infinite-trace statement. No change of graphical medium removes that native proof obligation.

### Probabilistic contracts

The pathwise theorem is not a claim about every probabilistic task. If the brief permits error probability, almost-sure termination, or expected cost, specify normalized measurable transition kernels and acceptance events independently, with a well-defined operational probability law. Quantify over permitted measurable nonanticipating environment strategies. Keep all probability mass: illegal actions are failures, and a required source nonresponse is failure or nontermination according to the declared contract. The resulting native execution law gives terminal time `τ`, whole terminal history `H_τ`, and nonnegative cumulative cost `C_n` through `min(n,τ)`.

The corresponding obligations include, when requested,

\[
\lim_n\Pr(\tau\le n)=1,\qquad
\lim_n\Pr(\tau\le n\land G(H_\tau))\ge1-\varepsilon,
\qquad
\lim_n\mathbb E[C_n]\le B. \tag{3}
\]

Each terminated run is counted once. Countable additivity over first terminal times gives the first two limits; the nonnegative cost prefixes increase to total cost, giving the third by the corresponding monotone sum/integral. Finite random alphabets give finite-prefix sums; more general formal kernels give the stated integrals. Expected bounds do not imply worst-case bounds. The native proof obligations and their certificates now concern probabilities and costs under that law. No probability law for human reading is inferred from unmeasured behavior.

## 4. Constructive discovery and the cost of finding the warrant

Fix a decidable sound checker for finite derivations from the admitted native evidence, source laws, reader semantics, and purpose declarations. Candidate generators are finite programs producing a complete constructor, renderer, convention, reader, and derivation. Their auxiliary definitions are unrestricted within the faithful mathematical presentation. The checker accepts a warrant; it does not ask an expert whether an arbitrary picture looks useful.

At stage `k`, run every binary program of length at most `k` for `2^(k−length)` simulated steps, including its certificate checking, restarting at each stage. This stage uses at most `(k+1)2^k` simulated steps. If a program of length `ℓ` produces and verifies a valid design within `t≥1` steps, it succeeds by

\[
k=\ell+\lceil\log_2t\rceil.
\]

Summing the stage budgets gives less than

\[
4\bigl(\ell+\lceil\log_2t\rceil+1\bigr)2^\ell t \tag{4}
\]

simulated steps. Interpreter, enumeration, and evidence-acquisition costs are additional actual charges. Domain-specific derivation and counterexample-guided proposals may run as a finite, separately charged prepass, or receive a fixed bounded share of interleaved work. In the latter case, multiply the schedule bound by the reciprocal of its guaranteed work share. Unrestricted heuristic priority could starve the fair schedule and is not covered by this guarantee. Equation (4) is a bound in terms of a successful generator, not a claim that its potentially enormous value fits the original discovery budget.

The search runs offline on already acquired native evidence and symbolic source/access laws. It must not restart competing destructive experiments. Source-dependent assistance is recorded evidence with acquisition costs. A mathematical statement cannot become evidence merely by being named an axiom or certificate.

If no certificate is found before `D`, record the expenditure and remaining native obligations. Do not conclude that no feasible design exists. A conditional construction must identify a concrete native equation, record, reader capability, resource allowance, or preference and show what the already specified construction accomplishes under it. "An expert supplies a useful picture" is not such a premise.

### A general native-protocol compiler

Suppose a native preparation/response protocol already solves the complete task with the same role permissions and query timing. The independently specified reader must be able to read its finite labels, execute its primitive calculations and lawful source actions, retain the required working store, follow its control transitions, and emit its native outputs. Compile each phase to a finite labeled control graph; transmit only the preparation data actually available to the recipient. A reader step reads the labeled operands, performs the declared native calculation or lawful source action, records its result, and follows the indicated transition. Induction on the native execution proves the diagram's readback. A symbolic listing with the same operations is an equally valid fallback.

This gives a construction without supplying a visual interpretation. Its memory, teaching, instruction retrieval, arithmetic, source, and output costs are charged. An algorithm answering `h(j)` by querying a source does not compile into a recipient denied postconstruction source access. Nor does a correct compiler prove that its result fits the budget of an arbitrary specialized diagram. If it exceeds the brief, that fact is a conditional alternative rather than an impossibility proof.

### Infinite source access: certified evidence covers

For a separate nonfinite access theorem, assume countably named, total, independently available, persistent, nondestructive observations with finite readable reports. A finite evidence clause `e` specifies finitely many name/report pairs. Its compatibility class comprises all legal native situations and purpose declarations yielding those reports.

A certified evidence cover is a computably enumerable family `(e_i,H_i,c_i)` in which `c_i` proves that the native response protocol `H_i` satisfies the **whole** task for every situation compatible with `e_i`, and every legal situation satisfies at least one clause. Check certificates before seeking observations. Fairly enumerate verified clauses and obtain their required observations. A covering clause eventually appears and its finitely many total observations finish, so the procedure terminates with a warranted protocol.

Conversely, a terminating constructor that emits these whole-clause certificates supplies such a cover by its finite terminating computations. This proves a nonfinite constructive characterization relative to the certificate interface. A native solver compiler then gives actual marks with its extra costs. An arbitrary cover is insufficient for destructive or mutually incompatible experiments; retain the complete legal strategy tree in that case. Finite determination also does not imply effectiveness: a discrete input may be fully observed while its specified output function is not computable under the available access.

## 5. Principled limits and constructive alternatives

### Small completed figures can require large discovery work

Let `h:{0,…,N−1}→{0,1}` have exactly one value `1`, at unknown index `k`. Native access permits only point inspections `h(j)`. The recipient has no later source access and must answer every unannounced membership question. A completed artifact can display binary `k` in `⌈log₂N⌉` source-dependent bits; the fixed reader compares the question with that numeral.

Nevertheless every exact deterministic constructor needs `N−1` inspections in the worst case. Answer `0` at each newly inspected position. Before `N−1` distinct inspections, two possible marked positions remain. They give the same entire preparation transcript but require different answers to a membership question. No drawing, internal reasoning, or assistant using the same charged access can distinguish them. Conversely inspecting `N−1` positions suffices.

Allow `q` point inspections and `b` bits of arbitrary native-dependent assistance, interleaved adaptively. Exact discovery is possible precisely when

\[
N\le(q+1)2^b. \tag{5}
\]

The assistance protocol supplies at most `b` binary replies. Uncharged timing, framing, silence, or variable message lengths cannot provide an additional channel.

A point inspection gives at most one positive marked case and a continuation with `q−1` inspections. An advice bit gives two continuations with `b−1` bits. Induction bounds the number of distinguishable marked cases by `(q+1)2^b`. Conversely partition the indices into at most `2^b` groups of size at most `q+1`, receive the native group index, and inspect all but one member. The work needed to obtain that advice is additional; if the helper uses the same point interface, its inspections remain subject to the first bound.

For randomized strategies whose success means the **entire membership policy** is correct, uniformly for every marked case,

\[
p\le\min\left(1,\frac{(q+1)2^b}{N}\right). \tag{6}
\]

Fixing the random choices gives a deterministic strategy correct on at most `(q+1)2^b` cases. Averaging over a uniform marked index proves the bound; symmetrizing a maximally successful deterministic strategy over permutations attains it in the abstract advice model. A claim about just one randomly selected membership question would be a different task.

After insufficient zero reports, a useful qualified display lists the remaining possible indices and the joint promise that exactly one is marked. It answers `0` with certainty outside that set and returns the possible-answer set `{0,1}` within it when more than one remains. A native certificate `h(k)=1` changes the conclusion and can be checked by one inspection; discovering it is still charged. The supplied figures and executable reader realize both qualified and completed forms without hidden identifiers.

### Choosing a purpose can cost information

Before a future specimen `x∈{0,1}^N` arrives, an interested person selects one coordinate `i`. The designer receives at most `b` binary preference replies, then fixes a family-level encoder transmitting at most `K` specimen-dependent bits. The recipient knows `i`. The adviser does not know the future `x` and cannot smuggle its answer into the preference reply.

This is possible exactly when `N≤K2^b`. A clarification leaf compatible with `m` coordinate purposes needs to preserve all `2^m` possible answer vectors, so `m≤K`; at most `2^b` leaves cover at most `K2^b` coordinates. Conversely clarify a group of at most `K` coordinates and display those bits. The extra premise is an independently meaningful native interest, not a visual choice.

More generally, if every obtainable finite transcript at a legal case is compatible with cases having no common acceptable complete policy, no sound terminating constructor can finish that case. Its final transcript would contradict the common-policy condition (2). Finite interval information about an arbitrary real, for example, can leave zero and a nonzero value indistinguishable. A native separation bound, an exact symbolic certificate, or a qualified interval result changes the premise. This is an evidence obstruction, not merely a theorem-prover limitation.

### Other distinctions that must remain explicit

- Mathematical meaning under a bijective redescription does not by itself preserve retrieval, teaching, or bit-operation costs. Supply the forward and inverse maps and account for their execution.
- A fixed finite-resolution coordinate plot, without an exact incidence code, exact labels, or further access, does not generally determine rational incidence: a sufficiently small rational perturbation within the same raster cells can change collinearity. A constructor can instead compute incidence and display its Boolean answer; that computation and its source access are charged. Other legitimate alternatives are exact displayed coefficients and rational arithmetic, or a stated separation/precision guarantee with qualified answers near its boundary.
- Arbitrarily long rational inputs cannot receive a uniform finite input/output time guarantee without a size or access premise. Mathematical correctness for all rationals and an observed finite reading session are distinct claims.
- A finite reader experiment establishes the recorded responses. Population-wide noticing, learning, or error claims need their own empirical evidence and assumptions.
- Missing native proofs, insufficient source information, exceeded resources, and a refuted design are different findings. None may be substituted for another to make a brief appear finished.

The original finite synthesis theorem remains an exact control when its finite hypotheses hold. The present relative calculus and certified search account for finite executable constructions over infinite native families; the evidence and cost theorems state why neither information nor mathematical work can be assumed free.

## 6. New independent handoff: an infinite subject and unresolved purposes

The second selector began with no inherited history and read no previous method, trial, or report. It chose the single infinite group

\[
f(a,b):\mathbb Q\to\mathbb Q,\quad f(a,b)(x)=ax+b,
\qquad a\in\mathbb Q_{>0},\ b\in\mathbb Q,
\]

with composition

\[
(a,b)(c,d)=(ac,ad+b).
\]

The public brief left the intended use unresolved among commutation, conjugacy, and iterative roots. The selector committed a private preference and hidden questions before the designer saw the brief. The method was frozen before the root read the public brief. A fresh designer received only that method and native brief.

The designer used its three permitted questions to ask which purposes matter, whether their answers must satisfy a joint constraint, and what constitutes a complete native answer. The independently committed answer selected commutation and conjugacy, required **every** witness and exact negative decisions, and required a chosen conjugator to carry one complete centralizer bijectively onto the other. Iterative roots were explicitly excluded. The clarification supplied no geometric operation or new mathematical lemma.

### How the proposal was obtained

Before clarification, the designer expanded the native products, inverse, conjugation, and powers. Clarification of the joint requirement then caused it to apply conjugation to a variable transformation `g`, not merely to the given `f`. These calculations led to coefficient coordinates and a simultaneous transformation of their whole parameter space.

Equality of functions is equality of the coefficient pairs: evaluation at `0` identifies the constant coefficient, and evaluation at `1` then identifies the multiplier. Thus these coordinates lose no native distinction. Commutation gives

\[
fg=gf\iff (a-1)d=b(c-1). \tag{7}
\]

For nonidentity `F=(a,b)`, this is the line through `I=(1,0)` and `F`, restricted to rational points with positive first coordinate. For identity, equation (7) is identically zero and the answer is the entire allowed rational domain. For a nonzero translation, the line is vertical. These exceptional cases follow from the native equation rather than an exception inferred from a sketch.

The administrator subsequently replayed the decisive coordinate choice by solving an inverse-reading constraint. With an unknown origin `(r,z)`, mathematical collinearity requires

\[
(a-r)(d-z)-(c-r)(b-z)=0.
\]

Comparing its polynomial coefficients with (7) uniquely gives `r=1,z=0`. The runnable polynomial checker establishes this identity for all rational substitutions. It also rejects the unshifted origin: `(a,b)=(2,1)` and `(c,d)=(3,2)` commute, but their determinant about `(0,0)` is `1`. This replay occurred after the designer communicated its proposal; it is corroboration, not independent discovery or a rewritten chronology.

For `u=(s,t)`, native multiplication gives

\[
u^{-1}=(1/s,-t/s),\qquad
ufu^{-1}=(a,sb+(1-a)t). \tag{8}
\]

For `h=(A,B)`, all conjugators therefore solve `A=a`, `B=sb+(1-a)t`, `s>0`. The complete classification is:

| Native case | Complete conjugator set |
|---|---|
| `A≠a` | Empty; conjugation preserves the multiplier |
| `A=a≠1` | `(s,(B−sb)/(1−a))` for every positive rational `s`; choose `s=1` for a witness |
| `A=a=1`, `b=B=0` | Every `(s,t)` with positive rational `s` and rational `t` |
| `A=a=1`, exactly one of `b,B` is zero | Empty |
| `A=a=1`, both nonzero and `B/b>0` | `(B/b,t)` for every rational `t` |
| `A=a=1`, both nonzero and `B/b<0` | Empty; the required multiplier is not positive |

These solve a necessary-and-sufficient equation, so they describe every witness and every negative case. They cover an infinite family, not a finite list of examples.

### Why the two readings work together

Using the same chosen `u`, the complete parameter space transforms by

\[
T_u(c,d)=(c,sd+(1-c)t),\qquad
T_u^{-1}(c,D)=\left(c,\frac{D-(1-c)t}{s}\right). \tag{9}
\]

Write `R_f(c,d)=(a−1)d−b(c−1)`. If `h=ufu⁻¹`, direct expansion proves

\[
R_h(T_u(c,d))=sR_f(c,d). \tag{10}
\]

Because `s>0`, one residual vanishes exactly when the other does. Formula (9) is an inverse on the entire positive-rational-multiplier domain, so every commuter of `h` has a unique preimage commuting with `f`. This proves the required **complete-set bijection**, including identity and translation cases. An endpoint correspondence for `f` and `h` alone would not establish it.

The delivered atlas has four views: centralizers; every conjugator; whole-set transport with the chosen `u`; and translations/identity. Exact printed equations decide rational questions. The plots display examples and relations; finite pixels are not treated as an exact incidence oracle. Complete infinite sets are recovered as exact parametrizations, with their rational domains printed explicitly.

### Independent comparison and preparation costs

A separate fresh control designer received the native brief and clarified use, but not the working method or the new designer's output. It prepared a complete native reference and a strong four-view Cartesian diagram. Both control conditions used the same derived mathematics and were prepared together; the full preparation interval is charged to each. A `list_agents` call accidentally exposed an unrelated marker-query summary to that control designer. It disclosed no affine-group design and no cited file was opened, but the exposure is retained in the audit rather than described as complete isolation.

| Construction | Elapsed preparation to freeze | Independent allowance | Mathematical/executable evidence |
|---|---:|---:|---|
| New designer's four-view atlas | 897.7375 seconds | 2,100 seconds | Complete algebraic proof and 76,769 exact assertions, including a separate rational row-reduction check |
| Native and prepared-diagram controls | 866.116760 seconds, charged to each condition | 2,100 seconds each | Complete algebraic proof; 625 membership comparisons, 625 generated centralizer members, 625 conjugacy pairs, 2,725 generated conjugators, 15,625 transport triples, 25 inverses, five invalid-input checks, and one large exact-input case |

The designer received two administrator reminders: distinguish exact equations from finite pixels, and distinguish all-rational correctness from uniform time on arbitrary input lengths. Both are recorded assistance. The control retained its failed optional native-HTML screenshot attempts; the canonical native handoff is Markdown. Its prepared SVG/PNG views were rendered and inspected. All baseline figures and conventions were frozen before hidden questions were given to recipients.

The new designer's ablation removes geometry but retains the exact printed relations. Every promised answer and exact arithmetic count survives. Therefore this experiment establishes no unique geometric acceleration. The complete native reference is an admissible result of the design method. A preference for the atlas as an explanation would need additional reader evidence or a declared preference. A warranted alternative need not be misreported as superior to a strong symbolic solution.

### Unannounced native recovery

Three fresh recipients received, respectively, the new atlas, the independently prepared diagram, or the direct native reference. All received the same native access and could perform their own exact rational arithmetic. Supplied executable backends were omitted from every reading condition, including the optional control backend. The two diagram recipients visually inspected their four PNGs. They retained their aid and learned conventions between questions. Six previously committed questions were then revealed sequentially, with no correctness feedback before all answers froze.

The independent selector graded **18/18 answers correct** from its original native key and laws, without inspecting the aids. The questions required a complete commuting family and two membership decisions; every conjugator for a nontranslation pair; a commuting but nonconjugate translation pair; a multiplier obstruction covering every conjugator; a whole-set correspondence under a chosen conjugator; and identity/translation exceptional cases.

For the joint question, every recipient recovered

\[
f(x)=4x-6,\quad u(x)=2x-7,\quad g(x)=3x-4,
\]

\[
h(x)=4x+9,\qquad k(x)=3x+6,
\]

and the complete families

\[
C(f)=\{x\mapsto cx-2(c-1):c\in\mathbb Q_{>0}\},
\quad
C(h)=\{x\mapsto cx+3(c-1):c\in\mathbb Q_{>0}\}.
\]

They established that the displayed map sends each source parameter `c` to the target member with that same `c`, and its inverse recovers every source member. Their responses cite the actual printed formulas and labeled relations used. They do not merely identify a resemblance or produce one sample witness.

| Recipient condition | Correct answers | Preparation | Full recorded session | Conservative first-read-to-common-completion interval |
|---|---:|---:|---:|---:|
| New atlas | 6/6 | 18.439865 s | 749.163608 s | 793.111334 s |
| Direct native reference | 6/6 | 10.351026 s | 435.500972 s | 471.053406 s |
| Prepared diagram | 6/6 | 29.840186 s | 406.908060 s | 466.616949 s |

All preparation intervals satisfy 300 seconds and all complete/outer intervals satisfy 1,200 seconds. They include unequal administrative waits and do not support a speed ranking. Local per-question timestamps did not identify the exact instant a message reached an agent; complete-session clocks and conservative parent intervals provide the defensible resource findings.

The grader checked all 36 answer-file hashes and all 18 JSON/Markdown pairs. The six new-atlas Markdown files have an additional final newline relative to their JSON strings; all other characters agree. That discrepancy remains unmodified. Exact arithmetic and recorded family identities have runnable checks. Necessity, completeness, and correspondence between prose and formulas were graded manually; the program does not claim to prove arbitrary prose. The experiment establishes recorded software-agent construction and reading behavior, not human performance or a causal advantage of the method over the control.

Evidence is retained in `selector2/grading.md`, `grading.json`, `baseline_replay.py`, the three recipient directories, and `administrator_timing.json`. The portable baseline verifier checks 212 manifest entries covering 127 unique committed files, checks the 18 answer pairs, executes six native verification groups in a temporary copy, and confirms 140 original input files are unchanged. The executable group results and the preserved manual grades remain distinguished.

## 7. Transfer: a changed law and a preserved mathematical meaning

The selector committed both transfers with its original brief, then released them only after baseline construction and recipient answers had frozen. The original atlas designer received the changed law; the independent prepared-control designer received the matrix redescription. Each revised its own frozen construction. Neither received the other transfer, hidden recipient questions, answer keys, or recipient answers. The transfers test two specified adaptations; they are not a comparison of the designers on identical transfer work.

### Changed multiplication

Keep the same native pairs, rationality conditions, and positive first coordinate, but replace composition by

\[
(a,b)*(c,d)=(ac,b+d).
\]

This is a different group. Its identity is \((1,0)\), its inverse is \((1/a,-b)\), and its operation is commutative. Hence, writing \(B\) for this group,

\[
C_B(f)=B,\qquad u*f*u^{-1}=f
\]

for every permitted \(f,u\). Consequently,

\[
\{u:u*f*u^{-1}=h\}
=
\begin{cases}
B,&h=f,\\
\varnothing,&h\ne f.
\end{cases}
\]

Every chosen valid conjugator induces the identity bijection on the whole centralizer. Its inverse is also identity. Equality of centralizers alone gives no conjugacy decision here: all centralizers agree while distinct native pairs are not conjugate.

These statements follow directly from the new law. In the conjugate the first coordinate is \(sa/s=a\) and the second is \(t+b-t=b\). The baseline determinant condition, nontrivial conjugator families, inverse formula, and slanted transport no longer supply the required answers. Reusing them would be mathematically wrong.

The designer replaced the four-view atlas with one view showing the entire domain as every commuting set, equality as the conjugacy test, and identity as the complete-set correspondence. A 309-word convention includes the native proof. The unchanged source restrictions remain printed. The old atlas, failed implications, exact counterexamples, and new verification remain available; none of the 46 committed baseline files changed.

A new recipient received only this handoff and its native text, with no supplied executable. Its three hidden questions required a product and complete centralizer, the complete conjugacy classification, and the same-witness whole-set correspondence. It returned both products of \((2,3)\) and \((5,7)\) as \((10,10)\), rejected conjugacy between \((3,-4)\) and \((3,2)\), and proved the full identity correspondence with inverse recovery. Independent grading passed all three answers.

### Matrix redescription

The second transfer instead uses ordinary matrix multiplication on

\[
\mathcal M=
\left\{
M(a,b)=
\begin{pmatrix}a&b\\0&1\end{pmatrix}
:a\in\mathbb Q_{>0},\ b\in\mathbb Q
\right\}.
\]

Define

\[
\Phi(f(a,b))=M(a,b),\qquad
\Psi(M(a,b))(x)=ax+b.
\]

Evaluation at \(0\) and \(1\) proves equality of affine functions is exactly equality of their coefficient pairs. Entrywise matrix equality therefore proves that \(\Phi,\Psi\) preserve and reflect equality and are inverse bijections. Direct multiplication gives

\[
M(a,b)M(c,d)=M(ac,ad+b),\qquad
M(a,b)^{-1}=M(1/a,-b/a).
\]

Thus \(\Phi\) is an isomorphism of the original group with \(\mathcal M\). It follows, by substitution and equality reflection, that

\[
fg=gf\iff\Phi(f)\Phi(g)=\Phi(g)\Phi(f),
\]

\[
ufu^{-1}=h
\iff
\Phi(u)\Phi(f)\Phi(u)^{-1}=\Phi(h),
\]

and

\[
\Phi[C_A(f)]=C_{\mathcal M}(\Phi(f)).
\]

The equivalence quantifies over every \(u\), so it preserves every conjugator and every empty witness set. The same equation for a variable \(g\) preserves the chosen-conjugator centralizer bijection and its inverse. No mathematical case changes.

The control designer preserved views 1–3 byte for byte, for both SVG and PNG. It replaced view 4 with the forward/inverse maps, native multiplication, equality argument, output conversion, and preservation proofs. The new adapter requires reading and validating the four matrix entries, extracting the two coefficients, and returning every result as a matrix with its fixed lower row. These operations and their bit costs are additional; semantic equivalence does not make conversion free. All 19 committed baseline files remained unchanged.

A fresh recipient received only the matrix adapter and four PNGs. The optional executable was withheld. For the hidden input

\[
F=M(7,-12),\quad G=M(3,-4),\quad U=M(1/2,5),
\]

it recovered

\[
UFU^{-1}=H=M(7,-36),\qquad
UGU^{-1}=K=M(3,-12),
\]

and all four complete centralizers:

\[
C(F)=C(G)=\{M(s,2(1-s)):s\in\mathbb Q_{>0}\},
\]

\[
C(H)=C(K)=\{M(s,6(1-s)):s\in\mathbb Q_{>0}\}.
\]

It gave the exact correspondence

\[
M(s,t)\longmapsto M(s,\tfrac12t+5(1-s))
\]

and inverse

\[
M(s,t')\longmapsto M(s,2t'-10(1-s)).
\]

Its second answer supplied the complete inverse-isomorphism proof and stated precisely why no mathematical conclusion needs revision. It cited the formulas visibly printed in the adapter and diagrams. Both answers passed independent grading.

### Costs, frozen records, and scope

| Transfer | Producer preparation | Producer allowance | Recipient preparation | Full recorded recipient session | Conservative first-read-to-parent-completion interval |
|---|---:|---:|---:|---:|---:|
| Changed law | 273.220781 s | 900 s | 23.583846 s | 211.654521 s | 245.047108 s |
| Matrix redescription | 501.498109 s | 900 s | 16.292490 s | 228.546157 s | 352.577432 s |

Both preparation intervals satisfy the 300-second reader allowance, and both full and conservative reading intervals satisfy 1,200 seconds. The matrix parent interval includes 124.031275 seconds between recipient freeze and the administrator's observation of completion. Those seconds are retained; they are not attributed to mathematical solving. These observations provide budget compliance for these sessions, not a speed comparison.

Independent transfer grading passed **5/5 answers**, checked **10/10 frozen answer hashes**, and found **5/5 exact JSON/Markdown agreements**. Three supporting-record hashes and the matrix freeze checksum also matched. Its executable replay checks the arithmetic, submitted parameter families, and 16 general symbolic identities; completeness arguments and arbitrary prose are graded manually. The matrix recipient recorded one SyntaxError in a recording command before execution, with no file reads or writes from that command. No mathematical answer was corrected.

The separate producer-only verifier checked 103 committed file-hash entries for 100 unique files plus the matrix aggregate hash, reproduced all recorded producer checks in temporary copies, and confirmed 103 original inputs were unchanged. The law checker performs 85,659 exact assertions. The matrix checker includes 625 products, 25 inverses, 25 encoding round trips, 15,625 transport triples, eight invalid-input rejections, and five matrix protocol cases, in addition to its baseline coordinate checks. These finite checks support the implementation; the displayed algebra proves the infinite-family statements.

All five delivered PNGs have 1600 × 1000 pixels. The law SVG specifies 1152pt × 720pt with the same aspect ratio. An initial wrapper preflight incorrectly assumed integer pixel dimensions for every SVG. That wrapper failed before running a child verifier; its corrected unit-aware check and the failure record are retained. Frozen artifacts were not edited.

The evidence is in selector2/transfer_grading.md, transfer_grading.json, transfer_replay.py, the two transfer and recipient directories, transfer_administrator_timing.json, and transfer_verifier_execution.md.

## 8. What the full set of handoffs establishes

The new study extends the three original independent briefs. Their complete original report and evidence remain byte-identical in prior_evidence/; their construction, failure, correction, and resource findings have not been rewritten.

| Native specification | Required reasoning and construction | Decisive failure or revision | Verified finite range |
|---|---|---|---:|
| One fixed priced procurement instance | Preserve every optimum for arbitrary target/unavailability questions; delete a selection only by a proved dominance argument | Greedy choice and keeping one representative optimum fail; 71 irredundant selections suffice | 5,859 joint questions |
| Transition laws on 25 legal integer states | Keep exact stage-indexed reachability and a native witness; respect legal intermediate states | Endpoint arithmetic and globally visited states lose required distinctions; a changed operation introduces cycles | 3,750 joint questions |
| Five native bits and six linear measurements | Relate all source solutions to all valid dual parity readings and prove their values agree | A changed law requires an absolute coordinate; an unchanged prefix formula remains wrong | 2,048 original and 2,048 repaired joint cases |
| One infinite rational affine group | Derive exact solution families, complete negative cases, and transport by the same chosen witness | Identity/translation cases need distinct treatment; changed multiplication collapses conjugation, while matrix notation preserves it | Infinite-family algebraic proofs; 18 baseline and 5 transfer recipient answers |

The first procurement trial supplies a fixed-specimen opportunity: the useful artifact is prepared from that one instance. The transition trial concerns operational laws and paths. The linear trial concerns solution spaces and their dual constraints. The affine trial uses an infinite noncommutative group and a relationship between two independently meaningful readings. Their coverage is materially different, but their number is not the universal proof. The calculus and certified-search theorem supply that proof relative to their stated evidence premises.

The earlier recipients returned **20/20 correct native answers**. Their initial A/B questions were mistakenly disclosed together, so those records do not establish valid per-question timing. Supplementary A/B questions and the six C questions supplied eight sequentially administered answers whose conservative elapsed bounds met their time limits. Token costs were not measured, and full original-trial resource compliance was not certified. Those limitations remain in the original report.

The original executable visible-mark audit found a separate defect. One reader used XML row order and hidden class metadata rather than only the convention's visible relations. Reversing spatially disjoint row groups preserved the visible marks but changed 5,667 of 5,859 answers. Removing unused class metadata also broke the original readers. Corrected geometric/text decoders passed 80,622 comparisons across 17 explicitly checked harmless variants. The original frozen code and failed variants are retained. This correction was substantive: a native computation behind a diagram does not establish that the delivered marks support the claimed reading.

Every study includes direct native reasoning and a prepared reference. The procurement table, exact-stage procedure, linear calculations, and affine formulas have symbolic forms with the same native answers. The ablations do not establish a unique improvement due to geometry. That negative comparison is a legitimate design decision under Q199: when a symbolic solution suffices, the method may return it or offer the atlas as a separately warranted alternative without inventing an advantage.

The preserved archive distinguishes preparation, convention learning, native evidence retrieval, exact arithmetic, and output costs where measured. The continuation's producer and reader budgets were fixed before its constructions. The overall research, administration, review, packaging, and earlier failed investigations were not metered as one end-to-end discovery experiment; no global wall-time, token, monetary, or human-efficiency claim is made.

## 9. Completion and the boundary of the general claim

### A concrete stopping judgment

A particular design brief is complete when its declared outcome has the corresponding evidence:

| Outcome | Required evidence before that outcome may be reported |
|---|---|
| Warranted construction | Executable constructor, actual rendered marks and convention, native readback proof, lawful role/access behavior, joint-use proof, progress guarantee, and the promised cost bounds |
| Several warranted alternatives | Each alternative has its own warrant; any claim of incomparability or preference is proved under the declared comparison criterion |
| Conditional construction | A concrete independently meaningful native, access, reader, resource, or purpose premise; an explicit construction and proof of what follows if it holds; remaining acquisition work stated and charged |
| Proved limit | Competing compatible native cases, an access/information reduction, or a lower bound covering the claimed strategy class; a stated useful qualified or strengthened-premise construction when available |
| Incomplete work | No accepted warrant or limit has been obtained; record the failed obligations and expenditure without treating a timeout as impossibility |

The last row is deliberately not a completion certificate. The general calculus describes how to assess a brief; it does not make an unsuccessful individual attempt successful. A conditional result also does not assert that its condition is already satisfied.

For a set of views, prove correctness of the complete native response history. It must preserve the identities of selected witnesses, the domain of every parameter, and every required relation between answers. Two views with correct individual answers can fail a same-witness requirement. Another view is warranted when it retains a missing native distinction or makes a required operation affordable; it is not required merely because another consequence can be imagined.

If a common complete policy satisfies every still-admissible purpose within the fixed resources, clarification is unnecessary. If those purposes conflict, present the native distinction and ask for the preference, or return separately labeled conditional alternatives. A new purpose introduced after completion extends the brief; the earlier result continues to mean exactly what its recorded contract stated.

The comparison relation \(\preceq\) does not silently impose a canonical best diagram. Finding one fully warranted construction proves feasibility. Proving that no permitted competitor is better, or producing a complete Pareto frontier, requires its own quantified comparison certificate. Where the remit asks only for a sufficient useful design, exhaustive optimization is not an additional stopping condition. Where optimization is promised, it cannot be omitted.

For a reusable artifact, completion concerns its construction and its proved service contract, as specified in Section 3. It may support every finite admissible question history without ever receiving a final question. A finite observed session is evidence for that session; a proof, rather than the session's length, supplies the universal claim.

### The discrimination example

Let \(s_{12}\) and \(s_{23}\) denote exchanges of the first two and last two positions. The two recorded histories

\[
s_{12}s_{23}s_{12}
\quad\text{and}\quad
s_{23}s_{12}s_{23}
\]

have the same endpoint permutation, exchanging the first and third positions. Their first exchange records differ. An endpoint display therefore supports endpoint-position questions and can support constructing a possible history. It cannot certify which first exchange actually occurred when the source provides only the endpoint.

If the original chronological record is available, the first exchange is native evidence that the constructor may retain. If the purpose requires the whole actual history, preserve its event indices and exchanges; if it asks only for the first exchange, retaining the entire record is not logically required. If a joint use also asks for the endpoint, prove that the displayed chronological record composes to that endpoint. These are consequences of the same evidence and joint-policy obligations. The independent briefs in Sections 6–8 supplied new native material without preselecting the corresponding visual decision.

### What the boundary does and does not exclude

The boundary is **operational certifiability**, not finiteness of the native subject.

A native set, law, or family may be infinite. The source can supply a faithful finite mathematical description, lawful access to otherwise unobserved data, or an explicitly warranted ideal primitive. The artifact and its rules are finitely executable relative to those declared operations. Auxiliary mathematics may range over arbitrary defined sets and functions; any operation actually used must have its effectiveness and cost justified to the extent required by the brief.

The theorem applies to any faithful formalization of the actual permitted medium, access, and reader. It does not choose a convenient weaker interface and declare everything else outside the task. If faithfulness, a reader capability, or a physical access law is not established, that exact premise remains conditional. The lack of a model or translation is not an impossibility proof. The source or empirical contribution needed to establish it is named separately from diagram discovery.

Likewise, the progress premise is relative to an expressible accepted progress proof; it is not a necessity theorem saying every physically achievable process must have a particular natural-number rank. More general declared operations, well-founded arguments, probability laws, and infinite-trace contracts enter through their explicit native obligations. Sound finite certificates are discoverable under the fixed search. Semantic truth without an accepted finite certificate is not claimed to be enumerable.

The exact limitations in Section 5 are stronger findings in their specified settings. They exhibit indistinguishable native cases, prove the information/resource restriction for all admitted strategies, and give explicit alternatives under native evidence or preference premises. They explain why additional native work can be necessary even when the final figure is short. Neither a failed template nor a search timeout supplies those arguments.

Within this boundary, a proposed design contributes source actions, marks, reader operations, auxiliary mathematics, or a warrant for their native meaning and cost. The first three have the declared operational semantics; auxiliary mathematics supplies permitted definitions and lemmas; the warrant discharges the same obligations. The relative-completeness proof accounts for every such finite implementation, and the fixed certified search accounts for every accepted finite derivation. A new application can require a new domain theorem or observed reader fact without requiring a new rule of diagram-specific semantic justification.

### Q199 obligation audit

| Requirement in the request | Resolution |
|---|---|
| Independently fixed remit, access, purposes, resources, and outcomes | Section 1 defines the quantifiers and records input provenance; the second selector committed these before construction |
| Derive a proposal before knowing its decisive visual interpretation | Section 2 supplies inverse native constraints and native-first derivation; the fresh designer's recorded algebra led to the affine atlas; certified search needs no picture-recognition oracle |
| Try a materially different proposal when one fails | The scalar-order obstruction has graph and coordinate-family repairs; earlier greedy, endpoint, parity, and hidden-metadata failures retain their actual corrections |
| General coverage beyond successful examples or a chart catalogue | Sections 3–4 prove soundness, relative completeness, certified discovery, native-protocol compilation, and the nonfinite evidence-cover result |
| Unresolved interests, conflicting readings, extra views, and joint stopping | Clarification/common-policy criterion, explicit joint-history contracts, reusable service proof, and this section's stopping judgment |
| Independent designers, native material, fixed instance, linked readings | Four native briefs, including the fixed procurement instance and the affine same-conjugator requirement; procedural blinding and assistance are recorded |
| Actual native recovery from delivered marks | Original recipients, postfreeze visible-mark decoder audit, and 23 new baseline/transfer recipient answers; symbolic backends withheld in the new reading conditions |
| Changed law and preserved redescription | All three original transfers plus the new commutative-law revision and proved matrix isomorphism; changed and unchanged files identified |
| Same-access native and prepared-diagram controls; geometry ablation | Recorded for the original briefs and new affine study; no unestablished geometric or human advantage asserted |
| Substantive limits, extra premises, and useful qualified alternatives | Exact point-access/advice/purpose bounds, common-policy obstruction, lawful evidence-cover conditions, exact-label/precision alternatives, and executable qualified/completed marker figures |
| Complete deliverable rather than a research roadmap | The calculus, proofs, constructions, exact formulas, native programs, frozen records, figures, and replays are supplied now |

The general constructive account is complete at this stated relative boundary. It does not claim to decide the feasibility of every independently budgeted brief, to prove every true mathematical statement, or to predict unmeasured human behavior. Those are distinct additional guarantees. A counterexample that satisfies the declared operational and evidence premises yet cannot be handled by the obligations or certified discovery would refute the coverage theorem; a failed application under the actual budget remains an incomplete application unless a corresponding limit is proved.

## 10. Deliverables and reproduction

The final report is accompanied by a standalone figure gallery and a complete evidence archive. The archive preserves the original request, this report, all continuation source files and audit records, and the complete prior evidence tree. Historical frozen manifests remain unchanged. A top-level manifest records the packaged files.

After extracting the archive, run from its Q199-complete directory:

    python3 verify_all.py

The wrapper uses temporary copies to replay the continuation baseline verifier, transfer producer verifier, independent transfer grading replay, and original complete verification. It checks packaged hashes and returns a nonzero exit status on a failed check. Python 3.11 or later is the supported replay environment. Image renderers are not required to rerun the mathematical and integrity checks; the committed figures are supplied as PNG and SVG.

The replay distinguishes executable finite arithmetic, formal polynomial identities, and hash comparisons from manually checked prose proofs, declared source laws, procedural blinding, and observed recipient actions. A passing hash confirms byte identity with the committed record, not an independently authenticated event time. A finite test range does not replace the universal algebraic or coverage proof.

The detailed proof treatments are q199_continuation/coverage_analysis.md and adversarial_analysis.md. The frozen working method is method_v2.md. The root report's proposed repairs and their independent reviews are retained in closure_review.md, integrated_review.md, and final_closure_audit.md. The exact marker/advice constructions are executable in discovery_bounds.py; the rational polynomial certificates and inverse-origin derivation are in algebraic_obligations.py.

The standalone gallery embeds the actual committed PNGs, gives their source paths and hashes, and explains the meaning of the views. The evidence archive is required for the executable replay; the report and gallery can be read separately.

## 11. References and relation to prior work

The proofs in this report are supplied above and in the detailed analyses; the finite checks and observations are supplied in the archive. No claim of historical priority is made for program verification, exhaustive program search, the group calculations, or the underlying diagram forms.

The native project remit is fixed by the supplied request and its linked project snapshot:

- [Project aim and existing design methods, commit 0816c2c](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0816c2c/README.md).
- [Scope of existing constructions, commit 0816c2c](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0816c2c/docs/research/coverage.md).
- [Recording a subject's required views, commit 0816c2c](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/0816c2c/docs/domain-problems/develop-a-subject.md).

For the distinction between semantic correctness and relative completeness of a proof system, compare Stephen A. Cook, [“Soundness and Completeness of an Axiom System for Program Verification” (1978)](https://www.cs.toronto.edu/~sacook/homepage/soundness.pdf), together with its [1981 corrigendum](https://www.cs.utoronto.ca/~sacook/homepage/correction.pdf). The present proof explicitly uses reachable finite histories and the declared progress premise; it does not assume that all true native formulas are provable.

For program search restricted by correctness and runtime proofs, compare Marcus Hutter, [“The Fastest and Shortest Algorithm for All Well-Defined Problems” (2002)](https://www.hutter1.net/ai/pfastprg.pdf). Equation (4) is the independently derived restart-schedule bound used here. It is not an assertion that a universal search is practical under every original discovery budget.

The earlier complete report records the visualization-method literature used for task clarification, model validation, and constraints. Those works inform procedure; they are not substituted for the coverage proof or the native warrants in this report.




