# General construction and stopping theorem

This section replaces the earlier claim that a search over a stipulated bounded renderer language was sufficient for general coverage. The four obligations are separate: derive consequential distinctions from the native use; derive admissible reading procedures from independent access; cover every permitted physical implementation; and justify stopping for the actual cost promise. The proofs below discharge these obligations for a recognizable class of briefs. They do not infer a person's unreported capabilities from the mathematical subject.

## 1. Native validity generates observation requirements

For a native state \(x\), query \(q\), and response \(w\), let \(V(x,q,w)\) specify the promised native result. A response can be a decision, a tuple of readings, an inverse set, a path, or a proof witness. If the use requires pointing to inspected marks, retain the separate predicate \(E(D,x,q,w,h)\), where \(h\) is the actual observation history. The predicate must be fixed before choosing the figure.

For each response define

\[
U_{q,w}=\{x:V(x,q,w)\}.
\]

These sets need not be disjoint. A witness problem can have several valid responses at one state. Prematurely selecting one witness per state can therefore impose distinctions the task does not require.

Let \(G\) be a physically executable constructor. Its output includes every channel handed to the reader: marks, accessible metadata, selection identity, legends, and any delivered instructions. The reader starts in a fixed prior state \(r_0\). A synthesized procedure \(T\) may acquire instructions, make observations, navigate, remember results, compute, and return a response, but only through actions available from that prior. Let \(O_{T,q,h}\) be the set of physical handoff states from which history \(h\) is possible. For deterministic construction,

\[
K_{G,T,q,h}=G^{-1}(O_{T,q,h}).
\]

For nondeterministic construction, replace this inverse image with the relation: \(x\) belongs to \(K\) when at least one handoff state permitted from \(x\) can produce \(h\). Noise creates overlapping observation sets; it does not in general create equivalence classes. In the formula below, \(E(G,x,q,w,h)\) abbreviates the requirement that the original inspected-premise predicate hold on **every** physical construction/reading run compatible with \((G,T,x,q,h)\). Projecting those runs to their native state must not discard a failing premise reference or an uninspected required mark.

The synthesis constraint at every terminal history is the following, with \(w\) ultimately implemented as the candidate program's actual returned value:

\[
\boxed{\exists w\;\forall x\in K_{G,T,q,h}: V(x,q,w)\land E(G,x,q,w,h).} \tag{G1}
\]

For \(E=\mathrm{true}\), this is the requirement that every pulled-back observation set lie in one native witness set \(U_{q,w}\). The constructor and reader procedure are both unknowns. Their physical transition equations constrain which such refinements are realizable. Thus the procedure does not first select a chart, a crossing grammar, or a list of attractive features. It solves for a physical distinction that permits the native response.

**Necessity and sufficiency.** A reader with the same prior and history must return the same response. That response must be valid for every compatible state, proving necessity. A computable common response returned by an executable reader proves sufficiency. The computability, instruction acquisition, and execution qualifications are part of the candidate's validity, not free consequences of the existential quantifier.

For a deterministic answer function, incompatible states are those requiring different answers. For witness tasks the obstructions can require more than two states. The three allowed-response sets \(\{a,b\},\{b,c\},\{a,c\}\) have nonempty pairwise intersections but no common response. If the response alphabet has \(m\) values, every empty intersection has an obstruction of at most \(m\) states: choose, for each possible response, one state rejecting it. This derives finite multisource test obligations when responses are finite. It does not justify sampling finitely many possible real-valued witnesses.

Two readings of one selection use the same native variable \(x\). Replacing \(\exists x\,[P(x)\land Q(x)]\) by \((\exists x\,P(x))\land(\exists y\,Q(y))\) changes the promise. Likewise, an answer badge cannot replace inspected proof premises when \(E\) requires those premises.

## 2. Physical coverage is a proof about the device

Let \(P\) be every physical state permitted by the brief, including the display, active source selection, view state, accessible storage, constructor/reader control state, and delivered instruction memory. Let \(A\) be its available actions. A transition records successor state, observable result, and charged resource vector:

\[
\Delta(p,a)\subseteq P\times O\times\mathbb{Q}_{\ge0}^{k}.
\]

Constructor and reader have different information. The source remains the same throughout an execution. Constructor-private state is inaccessible after handoff unless it is transmitted through a permitted channel.

An abstract state map \(\pi:P\to S\) is complete only if the following obligations are proved for **every** permitted physical state and action:

1. Initial states, permitted source access, native selection identity, and required premise addresses correspond.
2. Available actions correspond. An abstract action has a physical implementation the acting party can select using information it actually possesses.
3. The complete successor, observation, and cost relation is preserved in both directions. When action names agree, the equation is

\[
\{(\pi(p'),o,c):(p',o,c)\in\Delta(p,a)\}
=\overline\Delta(\pi(p),a).
\tag{G2}
\]

4. Every abstract construction used by synthesis has a physical realization with the stated costs, including instructions and handoff.
5. Each actor's legitimate information is preserved and reflected: its initial knowledge, subsequently delivered observations, and accessible control/memory state correspond at the level on which its policy can act. Physical and abstract policies must be uniform on corresponding actor-information histories. A policy may not condition on an unobserved part of the complete abstract state. With bounded memory, the correspondence does not supply an additional free transcript. In particular, constructor-private source information cannot become reader information through abstraction.

**Operational coverage theorem.** Under these conditions every permitted physical constructor and reader procedure has an abstract execution with exactly the same possible observation histories, source bindings, premise references, and costs. Every synthesized abstract execution is physically realizable. Therefore correctness under (G1) and every accounted cost comparison are preserved.

**Proof.** Initial physical and actor-information correspondence establishes the induction base. Equation (G2) gives exactly the successor classes, observations, and costs at each action. Information correspondence makes translated policies uniform on the allowed actor histories, so action availability and implementability permit the corresponding action without additional information. Induction preserves the observations available to each actor, its admitted control/memory state, and the native binding. At termination the actual returned response is tested against every compatible native/physical run and corresponding premise address. The reverse inclusion in (G2), information reflection, and realization obligation prove the other direction. ∎

On a fixed digital raster, the full pixel array provides a direct physical state description. Every allowed palette assignment is an array, and addressed writes realize it. Text, wires, unfamiliar arrangements, and numerical symbols are then covered as physical images. If text has selectable metadata, or a view is interactive, those channels must also be included. Rasterizing away a useful channel does not preserve coverage.

A positive localization error does not establish a finite quotient. The intervals \([x-\varepsilon,x+\varepsilon]\) remain distinct observation supports for distinct centers. Their overlaps are not transitive. Finite pixel addresses, a finite digital observation interface, or a separately proved behavioral quotient supply the required reduction; an error tolerance alone does not.

This answers the construction-vocabulary issue precisely. A graphical language may be used as an efficient front end, but a completeness claim requires its compiled implementations to cover the physical behaviors without worsening the resources being compared. Otherwise its result remains a theorem about that language.

## 3. The decoder is an action sequence, not extra prior knowledge

An arbitrary decision tree is not automatically available to the reader. Fix the initial interpreter, mathematical knowledge, memory, and physical actions independently of the generated design. A new legend, control program, or convention must be acquired by actual transitions from that state. Charge transmitting or printing it, locating and reading it, interpreting or validating it, storing it, and executing it according to the contract.

A task-independent program interpreter is a permissible supplied capability. Its program bytes must still reach it. Counting description length while giving the reader the decoded program for free is invalid. The same restriction applies to the constructor: a lookup table must be loaded, and a native classifier must execute its source operations.

The physical compiler supplied with this response implements that handoff. Its reader initially has the fixed instruction interpreter and an empty program buffer. It reads each delivered bit, parses the header, validates every record, and only then executes the observations and return instruction. The original tiny synthesis remains a semantic-channel example; its uncharged arbitrary decoder does not establish an end-to-end reader optimum.

## 4. A recognizable class with an effective complete procedure

The following conditions can be checked from an explicit formal brief before knowing a successful figure.

**Physical specification.** The permitted devices and controls have complete operational descriptions satisfying Section 2. Programs, literal constants, actuator addresses, and new decoder instructions have finite descriptions over independently fixed alphabets. Preinstalled software and prior reader knowledge are fixed. Finite parameter choices are enumerated; a continuously selectable parameter needs an effective symbolic treatment and an attainment proof instead of an assertion that enumeration is finite.

**Positive resource accounting.** Costs are nonnegative worst-case resource vectors for one query or a declared finite session. The work coordinates sum charges from a finite set of nonnegative rational primitive-charge vectors. Every information-, control-, or computation-changing primitive contributes at least \(\delta>0\) to their sum; zero-cost transitions are allowed only with a proved elimination as behavior-preserving stuttering. Reading a new program symbol, native computation, training, and source-sensitive storage cannot hide arbitrary uncharged work. Bounded total charge must bound the newly supplied control description as well as the longest execution. Peak memory or physical area may be additional coordinates, but they do not replace the required additive work bound. A fixed complete machine with charged code loading and execution has this property. Repeated independent uses can reuse the same installed program; stateful unbounded sessions require a separate invariant or finite-state argument.

**Native validation.** Universal candidate correctness is decidable in the declared source theory. Two sufficient alternatives are finite native tables, or finite-dimensional real semialgebraic source/transition/validity relations with rational or effectively specified real-algebraic coefficients, bounded executions, and effective branching. In the latter case, unrolling the bounded machine yields a finite first-order formula over the ordered real field. Division is accompanied by a nonzero-denominator condition; square roots by their polynomial equation and sign condition. Real quantifier elimination decides the formula. This does not decide arbitrary rational-only domains or unbounded-integer domains by replacing them with real variables. Exact arithmetic operations use the resource convention supplied by the brief; no constant-time floating-point or arbitrary-precision claim follows. The finite rational primitive charges above make each bounded execution cost one of finitely many rational sums. Basu, Pollack, and Roy give the required real decision and sample-point procedures in *Algorithms in Real Algebraic Geometry*, Chapters 11–14, including Theorem 2.77. [S5]

**Feasible incumbent.** A complete, adequate baseline is physically realizable and has a certified finite worst-case cost. This may be the existing geometric view, exact text with its actual computation, or a direct native witness procedure. Providing a baseline does not privilege its geometry: it supplies an achieved resource bound.

The completeness claim is for every implementation admitted by those operational conditions. It does not depend on a researcher-selected set of charts or a manually chosen program cutoff. Finite tables give direct decidable checks. For an abstract description of a continuous device, its physical correspondence certificate is an additional proof obligation; a parser cannot infer empirical truth from prose.

## 5. Derive the stopping bound from a feasible result

Let \(c^0\in\mathbb Q_{\ge0}^k\) be the incumbent's resource vector and set

\[
H=\left\lfloor\frac{\sum_i c_i^0}{\delta}\right\rfloor.
\]

Every weak dominator of the incumbent satisfies \(c_i\le c_i^0\) for each coordinate, hence its total charge is at most \(\sum_i c_i^0\). Its newly supplied control description and longest charged execution are therefore bounded by the contract's finite bounds derived from \(H\). Enumerate all those complete physical implementations, validate (G1), and retain the nondominated implementations satisfying \(c\le c^0\).

**Incumbent-box theorem.** This procedure terminates. Every returned nondominated implementation is globally nondominated among all physically permitted implementations, not merely among an initial catalog.

**Proof.** There are finitely many admitted bounded descriptions. Bounded execution and the supplied decision procedure make every validation finite. The incumbent ensures nonemptiness. If an omitted implementation dominated a returned \(c^*\), it would satisfy \(c\le c^*\le c^0\), hence the same derived description and execution bounds. Physical coverage would place it in the search. Its strict domination contradicts retention of \(c^*\). ∎

This theorem requires no invented exchange rate between creation and use. It certifies an attained design that cannot improve one accounted resource without worsening another. It does **not** enumerate the entire unbounded Pareto frontier: a design spending more creation work for less reading effort may lie outside the incumbent's coordinate bounds. To cover that design, use its larger declared allowance, a corresponding incumbent, or a separately proved finite normal form.

If the brief supplies a positive scalar objective, every strictly better implementation is bounded by its attained incumbent value. Searching the whole resulting scalar sublevel set yields an attained global minimum. If the contract itself supplies complete finite machine state and a proved normal form for every successful behavior, the entire finite Pareto frontier can instead be returned.

Expected cost does not by itself bound the longest execution. Nor does a finite display bound a reader's memory or changing information. These cases require their own certificate. Zero-cost unbounded computation, free arbitrary constants, and unbounded untransmitted advice cannot be assigned a price merely to make the theorem apply.

## 6. Generate the native test suite from the same complete search

There are three distinct tests: whether a construction meets the native use, whether a reader protocol can obtain its response, and whether an unknown real reader has the assumed capabilities. Only the first two follow from the mathematical contract.

For finite native tables, test every lawful source and query against every permitted observation branch of each candidate. The task supplies the allowable responses; the device supplies possible histories. No favorable specimen is selected.

For an infinite native family with finite physical observations, derive a source equivalence from the **whole bounded candidate class**: two source states are equivalent when they have the same relevant native validity and the same possible transcript, response, premise, and cost outcomes for every admitted bounded implementation. If the class has an effective finite quotient, take one exact representative per class. Finiteness is proved, not inferred from a finite screen or from several passing examples.

For the semialgebraic alternative, an explicit construction is available. Unroll each bounded program, compose its primitive transition constraints, and form formulas expressing each possible discrete trace, terminal validity failure, required premise access, and cost bound. Eliminate hidden noise/state variables where necessary. Collect the finitely many resulting polynomial sign conditions and construct a sign-invariant decomposition of the full lawful scenario domain: native state \(x\), query \(q\), and every remaining varying capability or device parameter. Include equality strata. One algebraic sample from every nonempty cell is a complete conformance suite for those predicates; an invalid cell also supplies an exact counterexample and, when needed, a realizing error/transition witness. A fixed-query suite covers only that query. For an output with continuous values, retain its symbolic dependence and check its validity formula; matching discrete branch patterns alone does not imply equality of those outputs.

**Coverage proof.** Every compared correctness or cost condition is a Boolean combination of the constructed sign conditions. Their truth values are constant on each cell. The cells cover the entire lawful domain, so checking all cell predicates covers every native input. The procedure uses every implementation within the proved competitor bound, hence it does not silently select tests only for a preferred design. ∎

The delivered quadratic test generator implements the exact lower-degree specialization needed for the value-comparison protocols: line arrangements in the native reading plane, all inverse sign branches, and exact algebraic cut points along native affine histories. Its 167-cell and 163-cell suites certify those declared protocols. They are not claimed to be the full machine-program suite of this theorem. The all-device compiler separately exhausts its complete downstream physical class. These two scopes are explicit and their results are not multiplied into an unsupported optimum over arbitrary raw-coordinate encoders.

## 7. Partial reader facts produce conditional choices

Let \(\Theta\) be **all** reader/device completions consistent with the independent facts. A reader test that has not been performed supplies no additional fact. For a fixed promised result let \(\mathrm{Good}(\theta)\) be the set of acceptable *executable* designs under completion \(\theta\). This set can express scalar optimality, nondominance under stated resources, or an allowed tradeoff; it must not be narrowed to a unique optimum when the brief permits alternatives.

After a calibration history \(h\), a concrete design choice is justified exactly when

\[
\boxed{\bigcap_{\theta\in\Theta(h)}\mathrm{Good}(\theta)\ne\varnothing.} \tag{G3}
\]

The proof is the same common-response argument as (G1): a single history produces a single choice, which must be acceptable in every compatible completion. Conversely any common executable design is valid. A calibration procedure needs to identify a family with a common acceptable design, not necessarily identify the reader completely. Calibration itself must use permitted tests and charge its work. Training changes the reader and therefore needs transition semantics, not passive elimination of hypotheses.

For finite action and observation alphabets through a derived horizon, all causal response tables on those finite histories form a finite completion space. Impose every independently supplied consistency constraint, retaining a fixed completion throughout each run. This includes all finite-horizon behaviors permitted by those facts, even when a completion uses a larger hidden memory. It is valid only when those table constraints characterize the permitted completions; arbitrary local outcome choices cannot replace known cross-history correlations. With real parameters, an effective symbolic specification or another coverage proof is needed.

The supplied physical instance enumerates all \(2^4=16\) subsets of its four optional adjacent-pair observations, retaining guaranteed single-site observations. Its capability alternatives therefore cover that entire declared uncertainty family. It does not select only a convenient horizontal and vertical reader after seeing the desired figure. The two profiles displayed in the figure expose a strict, attained layout reversal; the full results give the other fourteen. Each profile-specific optimum has its own actually delivered decoder, so those optima form a conditional portfolio with the profile supplied before delivery. A duplicated image does not by itself give an unknown reader both optimized programs. The separate robust result uses one singleton-only decoder valid for all sixteen profiles; any additional calibration or program-selection operation would need its own charge.

Finite successful trials cannot certify a smaller worst-case error bound when larger-error models also permit every observed outcome. The missing datum is then a trusted physical guarantee or an explicitly statistical performance promise. A finite sample can support the latter only with its sampling and inference assumptions. No human performance conclusion is inferred here.

When (G3) fails, a conditional answer is still a complete response to the request: show the attained alternatives, name the capability or resource that selects among them, and give a realizable restoration. The horizontal/vertical/duplicated figures do exactly this. Their incompatible optima do not refute the general constructive goal.

## 8. Count invention separately and stop at the promised result

Use the lifecycle identity

\[
\text{total work for }n\text{ uses}
=S+C+A+n(R+U),
\]

where \(S\) is search and verification used to invent the design, \(C\) is its actual program/legend/table installation, \(A\) is reader acquisition, \(R\) is per-selection source computation/rendering, and \(U\) is reader use. Keep these as a vector when no exchange rate is supplied. A value already available to a competitor is not recomputed merely to disadvantage that competitor. A legend consumed once is not charged as freshly learned on every use unless the use really changes the reader or code.

The search theorem proves an implementation optimum or nondominance certificate after accounting for \(C,A,R,U\). Its own search work \(S\) is reported as additional creation work. It does not prove that exhaustive invention is the least expensive way to invent the result. For a one-shot answer an existing exact calculation can beat a newly synthesized display after this addition. The exhaustive compiler is supplied as a complete coverage experiment, with its candidate counts and measured run time, not as a claim of the cheapest design workflow.

This distinction also supplies a sound stopping promise. Once an attained implementation meets a global lower bound, or the incumbent-box certificate rules out every dominating implementation, further search cannot yield an unqualified improvement in the accounted implementation resources. A designer wanting a different creation/use tradeoff must state that new allowance. An incomplete heuristic search cannot assert the same certificate merely because its recent candidates stopped improving.

## 9. Resolution of the general goal

The reusable method is: derive native witness obligations; preserve all physical operations and costs; synthesize constructor and executable reader control jointly; derive conformance tests from the resulting complete behavior constraints; and use an achieved resource bound to cover all possible improvements. Missing reader facts produce the complete conditional choice problem (G3), with actual figures exhibiting the alternatives.

The theorem covers arbitrary changes of native laws, finite queries or semialgebraic uses, permitted physical media, and reader capabilities **within the checked formal conditions**. A changed law can alter the native witness cover, a changed use can make a previous quotient invalid, and a changed capability can alter the available observation cover. Each change reruns the same construction and coverage obligations. None requires retaining the preferred earlier chart or its feature list.

The main quadratic figure is one delivered design. The physical/compiler theorem is the class-level closure argument. The source-only conformance generator and the all-device executable are concrete, separately scoped instances. No impossibility claim about a stronger unrestricted optimizer is used to replace these positive construction and coverage obligations.

**[S5]** Saugata Basu, Richard Pollack, and Marie-Françoise Roy, *Algorithms in Real Algebraic Geometry*, second edition; [author-hosted text](https://perso.univ-rennes1.fr/marie-francoise.roy/bpr-ed2-posted2.pdf), Theorem 2.77 and Chapters 11–14. Only the established real-algebraic decision/sample-point machinery is imported; the physical coverage, cost-bound, and conformance arguments above are supplied explicitly.
