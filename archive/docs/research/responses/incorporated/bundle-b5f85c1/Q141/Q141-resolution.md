# Q141 resolved: generate a brief from source relations and a declared use

## 0. Result and limits of the claim

The method below takes a native source, the meanings and access contracts of a partial portfolio, and a broad purpose. It generates parameterized questions by closing source readings under construction, explanation, simultaneous observation and selection reuse. It then returns requirements, separating uses, executable repairs, dependencies and certificates for explicit scopes. A missing-task checklist is not an input.

Three different judgments are maintained throughout:

1. **The source defines the requested answer.** A quotient may have forgotten the requested history.
2. **The accessible portfolio information determines it.** This is a semantic condition.
3. **The specified reader can obtain it at the stated cost.** This requires an executable reading protocol, including any source access.

A fourth judgment concerns witness production. Preserving every yes/no answer does not automatically produce a named source witness. Section 5 supplies the extra condition. This distinction prevents a false completion theorem.

The deliverables are this proof, `design-brief.md`, the figures, complete Python programs, generated certificates, an independent checker, reproducible transcripts and a sealed independent-input comparison. Run `python3 code/run_all.py` from this directory. The finite engine implements the theorem in §4; the infinite results use the proofs in §§7–9, supported by exact executable arithmetic and codecs. No finite sample is presented as proof over an infinite source.

The resolution does not assert that a source uniquely determines a worthwhile human purpose, that every effective source admits a terminating complete analyzer, or that exact real arithmetic is an unaided inspection of finite pixels. These are substantive limits, proved or identified below, rather than remaining gaps in the claimed scopes.

## 1. The choices the method supplies

### 1.1 Inputs

Write the source as a many-sorted relational specification. Turn each constructor or operation into its graph. Retain its equations as semantic equality, rather than treating distinct terms as distinct values after quotienting. Constraints already specify relations. The input must say whether its semantics is the initial term algebra, a quotient of that algebra, one specified model, or a class of models. A claim about a class requires a proof valid throughout that class.

The portfolio contract records:

- each mark's denoted value or relation;
- each permitted inspection and its output;
- which operations compute from retained diagram data and which query the source;
- what a selected handle denotes, what copying it preserves, and what replacing it changes;
- which panels read the same selected value;
- which earlier execution records, if any, are retained;
- preprocessing, storage, interaction and arithmetic costs.

A pointer is not automatically a decoder. An opaque pointer may support aliasing while revealing neither the selected value nor a previous execution. A remote pointer that can retrieve the complete history is a priced source-access capability.

The method supplies a **purpose grammar**, rather than pretending to infer all human interests. Its parameters are:

| Parameter | Default for following, explaining and reusing a selection |
|---|---|
| Instance class | Every legal value of the stated native source |
| Starting handles | Actual source selections explicitly supplied; proposed readings supplied as query parameters |
| Terminal readings | The source's declared output sorts and readings; a numeric setting may be requested as a recovered output |
| Continuations | Every well-typed native constructor/command application allowed by the purpose |
| Explanations | Converse of each admitted graph; explanations retain all relevant input/output bindings |
| Earlier actual witness | Only a supplied execution record, or a predecessor value uniquely determined by the source |
| Simultaneity | All finite combinations on retained handles; declared aliases use one value and fresh selections use separate values |
| Changes of selection | Save/alias, reselect, fresh explanation, independent selection, forward bind and backward bind |
| Questions | Read; compatible alternatives; a possible witness; existential and universal tests; admitted Boolean combinations |
| Resource scope | A declared number of live registers for a finite certificate, or a uniform finite-script schema with explicit storage growth |

These are choices of ways to ask questions. They are disclosed before repairs. A different choice can give a different justified brief. In particular, allowing a new source-valued equality test can change the brief even if no sensor is added.

### 1.2 Purposes are decisions, with discriminating consequences

On free event histories, **forecasting totals after additions** needs only counts. **Auditing the actual record by repeated rewind** needs chronology. The case `AB` versus `BA` makes the choice consequential: the forecasts agree, and their predecessor totals differ.

On calibration settings, **checking readings and displaying all compatible settings** can be complete without choosing a sign. **Following the actual setting through a signed adjustment** can require the sign. With equal-center sensors, the settings `1` and `−1` both give `1`; adjustment by `+1` gives subsequent square readings `4` and `0`.

On the independently chosen cam source, **forecasting lamp behavior** has four semantic classes, while **identifying the installation in custody** distinguishes two tags within every class (§10).

These are reasons to choose, not claims that one purpose is intrinsically mandatory. Nothing in the same operation tables orders these objectives by value. A necessity statement below is always relative to a purpose, access contract and allowance.

## 2. Generate uses from graphs, with explicit selection identity

### 2.1 The portable calculation

For a source relation `R ⊆ S × T`, an observation `V:S→D` and an observed value `d`, define

\[
F_d=\{s\in S:V(s)=d\},\qquad
R[F_d]=\{t:\exists s\in F_d,\ sRt\}.                 \tag{1}
\]

The first set is an observation fiber; the second transports its members through a legal relation. Reverse explanation uses `R⁻¹`. This same calculation applies to event extension and sensor equations.

For linked panels `V₁,…,Vₖ`, with readings `d₁,…,dₖ`, use

\[
F_{d_1,\ldots,d_k}=\bigcap_i V_i^{-1}(d_i).           \tag{2}
\]

For independent selections, use `∏ᵢ Vᵢ⁻¹(dᵢ)`. Do not replace (2) with the product. Nor may a relation of compatible tuples be replaced by the product of its projected columns. Sections 7.5 and 10.4 give failures with individually attainable readings.

Every selected alternative is retained as a bound tuple, so a later continuation refers to that alternative. Copying a handle preserves the binding. Making a fresh independent selection adds a new binding. Semantic equality of two source values is distinct from aliasing one stored handle; two different execution records can also reach an equal source value.

### 2.2 The generated syntax

Fix a typed list of live registers. Compile each admitted source graph into transitions on register assignments:

For a graph with several arguments or outputs, bind the corresponding input/output register tuples; the old input tuple is read before any output slot is overwritten. The following one-input/one-output notation is its special case. Arbitrary finite graph arities therefore become binary transitions between whole assignments. The supplied register convenience compiler implements the one-sorted unary case used by the finite examples; the engine accepts any already verified finite assignment transition table.

- `bind R i j` reads the old register `i` and assigns a legal related value to register `j`; it retains `i` when `i≠j` and updates it in place when `i=j`;
- `explain R j i` binds a predecessor through the converse graph;
- `save i j` makes `j` an alias of `i`;
- `fresh S j` binds an independent value of sort `S`;
- `forget j` clears a register;
- `actualBack e j` follows the predecessor in an explicitly retained execution record `e`;
- each admitted source reading, output comparison or native equality test is a predicate on the assignment.

Overwrite is explicit. To retain both the old and new values, bind to a fresh register. Native identity comparisons, and tests of relations against an already selected independent target, are purpose options: they are not silently introduced by aliasing. A finite register bound is syntactic and can be checked before seeing any figure.

For truth questions the grammar is

\[
\varphi ::= \top\mid O=c\mid P\mid\neg\varphi
             \mid(\varphi\land\varphi)\mid\langle a\rangle\varphi.
                                                               \tag{3}
\]

Here `O` is an admitted native reading, `P` an admitted native test and `a` a compiled register transition. `⟨a⟩φ` means that some legal binding through `a` satisfies `φ`. Define `[a]φ = ¬⟨a⟩¬φ`. A conjunction is evaluated at one assignment; independent choices require separate `fresh` binds. Arbitrary finite depth is allowed.

Additional result constructors request the exact compatible tuple relation, a named compatible value, or reuse of an explicitly selected row. These are not reduced to truth preservation; §5 handles their output obligations. Native numerical parameters range over the declared legal numbers, not a finite test grid. The engine enumerates syntax or certifies a whole schema, rather than choosing scope by looking at the repaired figure.

For histories, `pop = addA⁻¹ ∪ addB⁻¹` is a definitional extension of the constructor graphs. Its diamond is the disjunction of the two converse diamonds; no missing task is supplied by adding the convenient name. The disjoint free-constructor graphs make it functional. Thus `readCounts(pop^(k+1)(h))` is generated for every natural `k` before choosing any suffix repair. For sensors, inverse graph application generates both single-sensor fibers and common-selection intersections, before any joint chart is proposed.

### 2.3 Three backward claims

For a legal relation `R`, keep these distinct:

1. **Recorded actual predecessor:** the predecessor in the selected relation record, or a uniquely inferable predecessor value.
2. **Possible explanation:** a member of the appropriate fiber or relation inverse image.
3. **All explanations:** a predicate true for every member of that set.

Report nonemptiness separately. A universal proposition about an empty set is logically true, but does not certify an explanation. Selecting one proposed explanation creates a selected hypothetical branch; it does not make that branch the earlier actual execution.

## 3. Requirements a designer can use

Each generated requirement is a record

`(purpose, source class, parameters, typed use, answer type, access, allowance, protocol, proof/dependencies, status)`.

The useful statuses are:

| Status | Required evidence |
|---|---|
| Closed for scope | An exact protocol and a certificate for every admitted use, including reuse/composition |
| Information residual | Legal selections with identical accessible information and different required answers |
| Witness residual | No uniformly valid named witness, or no permitted operation that binds one |
| Cost residual | An answer is determined, but no protocol within the allowance has been established; distinguish a lower bound from incomplete search |
| Search open | Exact unexamined syntax/resource/model region, with no claim of impossibility |
| Not a source fact | The proposed answer is not invariant under the source equations or needs absent provenance |
| Purpose decision | The candidate use is meaningful, but choosing it is not forced by the stated purpose |

The families generated by §2 are:

| Family | Parameterized task | Portfolio act/check | Why it belongs to this purpose |
|---|---|---|---|
| Continuation | Read `O` after any admitted finite source continuation from a selected handle | Follow a certified diagram operation or execute a priced decoder | Following a selection requires later readings to concern that selection |
| Explanation | Return the compatible bindings for a finite reading request | Inspect exact incidence/intersection, or compute the exact fiber | Working backward requires legal witnesses and refusals |
| Possibility/universality | Evaluate `may`/`all` over those bindings and later continuations | Mark/test the same alternative rows, with nonemptiness retained | An example does not establish a universal result |
| Simultaneous reading | Determine whether the entire requested tuple is compatible | Natural join on identical register names; product only after fresh binding | Separate marginal answers need not be jointly realizable |
| Reuse | Save a binding and continue from it after other questions | Preserve the handle and provenance reference | A later question must not silently select a different explanation |
| Actual predecessor | Read a uniquely defined or explicitly recorded earlier binding | Traverse a retained record, or use a proven unique inverse | The actual-record purpose differs from finding an explanation |

Dependencies form proofs, not just marks in a coverage matrix. For example, finite explicitly listed fibers plus decidable row predicates give possible/all answers; an infinite fiber instead requires a certified terminating quantifier procedure. Single-panel attainability does not give joint attainability; an exact joint singleton plus a valid lift gives recovery; recovery gives any computable continuation only when its computation is admitted and priced. For the sensors, two incomplete panels jointly determine the setting. For histories, a suffix and counters remain incomplete for unbounded rewind.

An implementation may still use exact set cover after these tasks and admissible repairs are derived. Semantically equivalent readings can have different execution costs. A duplicated or invertibly rescaled sensor does not create a new semantic distinction, although it can change the cost of reading a requested unit.

## 4. A generation, discharge and stopping theorem

### 4.1 Exact finite truth certificate

Let `C` be a finite set of legal register assignments, with finite effectively supplied lists of readings, predicates and transitions generated above. Let `E₀` identify assignments with identical base readings and predicate truth values. Given a partition `Eₙ`, set

\[
c\ E_{n+1}\ d\quad\Longleftrightarrow\quad
c\ E_n\ d\ \land\ 
\forall a:\ \{[z]_{E_n}:c\mathrel a z\}
               =\{[z]_{E_n}:d\mathrel a z\}.            \tag{4}
\]

**Theorem 1.** Iteration reaches a stable partition `E*` after at most `|C|−|C/E₀|` strict refinements. Two assignments are `E*`-equivalent exactly when every formula in (3) has the same answer at both. Every split has a finite generated separating formula. For a passive combined portfolio `V`, all these truth questions are determined exactly when

\[
\ker V\ \subseteq\ E^*.                                \tag{5}
\]

**Proof.** Each strict refinement increases the number of blocks, which is at most `|C|`. At stability base tests are constant on blocks and successor-block sets agree. Induction on (3) proves invariance: Boolean cases preserve equality; the modal case tests whether a reachable block satisfies the subformula. Universal truth follows by negation.

For the converse, every initial block has a characteristic formula: conjoin its observed-value tests and the positive/negative native predicates. Suppose all blocks at round `n` have characteristic formulas `χ_B`. A new block is specified by its old block and, for each admitted action `a` and old block `B`, either `⟨a⟩χ_B` or its negation, according to reachability. This is a finite formula that defines precisely the new block. Hence distinct final blocks have separating formulas. Equation (5) now follows in both directions: a conflicting portfolio fiber supplies a counterexample; otherwise evaluate the quotient formula on the block determined by the portfolio. ∎

The quotient construction concerns successor **classes**, not every pair of named source states. For example, it need not make `advance(L0,R1)` true merely because two tags are behaviorally indistinguishable.

### 4.2 What the executable proves

`requirements.py` applies (4) without inspecting domain names. Its only semantic inputs are native readings, relation tables and the purpose's converse option. It emits a formula DAG, characteristic formulas, a quotient, separating uses and coverage. `checker.py` does not import that generator. It starts with all base-compatible pairs, repeatedly deletes pairs that fail a forward/back matching condition, and independently computes the greatest bisimulation. It checks the partition against that relation, evaluates the formula DAG, verifies every characteristic formula, every quotient edge, each residual and coverage. Negative mutation tests are retained in `evidence/`.

`relations.py` supplies natural join, projection, renaming, exact finite fibers and a register compiler. The latter generates alias, independent selection, forget and forward/converse binds. It lifts native predicates separately from passive portfolio readings; admitting a native identity question does not expose its answer for free. Its registers store immutable source values, so aliasing means copying a binding. Distinct physical trials or execution identities must first be explicit source records if the purpose tests them. Independent selections that happen to have the same value are not distinguished by an undeclared record identifier. Thus simultaneous observation and reuse have stated source semantics.

For `N` compiled states, `A` relations and `M` admitted edges, a conservative core-refinement bound is `O(N(M log(N+1)+AN))`, including successor-signature sorting, before formula construction and serialization. With `P` native predicates, preprocessing includes their truth table and reading encodings. The straightforward implementation constructs at most `O(PN+N²+AN³)` formula references, with a DAG preventing recursive textual expansion; it also performs residual enumeration, converse construction and JSON processing. The independent pair checker has a safe `O(PN²+(A+1)N⁶)` elementary bound before evaluating the supplied formula DAG; DAG evaluation additionally visits its nodes/references and the relevant source edges. The loose pair bound allows `N²` deletion passes, `N²` tested pairs and `O((A+1)N²)` matching work per pair. For `r` registers over `n` one-sorted values, the compiler has `(n+1)^r` assignments, including unbound slots. Source/table construction and this growth must be charged.

### 4.3 From semantic completion to an actual reading protocol

Equation (5) is not by itself a diagram-reading algorithm of acceptable cost. A semantic completion certificate must be paired with:

- an implementation of each admitted base reading and transition on the retained diagram state;
- preservation of selection bindings and, where required, witness lifts;
- terminating exact set/Boolean and quantifier operations for the admitted question constructors (finite lists, or a proved symbolic class with effective elimination);
- a cost recurrence and an allowance that dominates it.

One checkable form of the local equations, for a diagram-data denotation `γ`, is `γ(step_R D)=R[γ(D)]`, `γ(filter_P D)=γ(D)∩[[P]]`, and `γ(join(D,E))=γ(D)⋈γ(E)`, together with exact projection, relative complement in a specified typed universe and nonemptiness. When raw source values are promised, `γ` denotes raw source tuples. Classes may replace values only for an explicitly class-valued output; Theorem 1 alone licenses truth preservation, not such a substitution in a raw witness task. Primitive procedures must terminate and produce a finite permitted output encoding throughout the admitted class. Actual-witness operations additionally need the lift in §5.

**Theorem 2.** If the base operations have such implementations and their local correctness equations hold, every finite well-typed script generated from them has a correct implementation. Its preprocessing is the declared construction cost; its running cost is the sum of the actual primitive calls, including calls over every retained alternative row. A scope is closed when these equations and bounds are proved for its whole parameter class, not merely checked on sampled scripts.

**Proof.** Induct on the syntax/execution length while maintaining an exact relation between source assignments and retained diagram assignments. A reading returns the specified value. A bind uses its exact relation and retains unchanged register references. A join matches identical register names, so no false pair is introduced. Projection discards only the explicitly forgotten register. Boolean/modal operations quantify over precisely the retained alternatives. Each witness-producing step satisfies §5. Thus the invariant and result hold at every prefix, including a reselected earlier handle. Primitive costs add along the same induction; branching charges each row visited. ∎

This is the stopping rule used for all infinite examples. Its local relation/fiber calculation is identical in the two native descriptions. Domain arithmetic supplies the local equalities; it does not replace the common generation and composition theorem.

### 4.4 Interactive access and baselines

The passive-fiber lower bound applies when all permitted diagram actions depend only on retained accessible data. If a reader can execute the real source, request a refreshed suffix, run a simulator or call a solver, two initially equal displays can yield different transcripts. Model that capability as an additional inspection/transition and charge it. Never apply a passive lower bound while giving the reader an unpriced source oracle.

A complete source copy is admitted whenever its storage and decoding fit the allowance. A symbolic decoder is admitted on the same terms. Rerunning the source solver is a protocol if its inputs and runtime are available. These can close semantic or algorithmic requirements without closing an unaided local-inspection requirement. The path repair, optimal history rank and sensor arithmetic below are all priced under this rule.

This construction uses, rather than excludes, the baselines in the request. View determinacy asks whether equal views force equal answers; constrained rewriting additionally asks for a reader in the allowed language ([Afrati 2011](https://doi.org/10.1016/j.tcs.2010.12.031)). Counterexample-guided refinement supplies the refinement pattern ([Clarke et al. 2000](https://doi.org/10.1007/10722167_15)). Here source graphs and the declared purpose generate their tests, separating contexts and bindings before a repair is selected. A source solver's failure to find a counterexample within a finite battery remains just that result.

### 4.5 The complete procedure and revision rule

1. **Admit the input.** Record its initial/model/class semantics, native graph meanings, selection topology, provenance and access. Verify a translation, or return the precise unproved translation obligation. Choose the broad purpose roles and output sorts in §1; record competing purposes when the choice is still open.
2. **Generate independently of repairs.** Instantiate every permitted native graph in the live-register positions; generate forward/converse bindings, same-assignment combinations and finite continuation syntax. Emit the parameterized question schemas in §3. The caller supplies neither their answers nor the missing ones.
3. **Normalize by proved semantic equivalence.** Keep a schema or finite characteristic basis rather than duplicating every syntactic spelling. A repeated/rescaled observation with a proved inverse conversion has no new semantic kernel. Preserve any distinct reader-cost claim. For a finite model, compute Theorem 1's fixed point and its separating formulas. For an infinite class, seek a proved exact symbolic description; bounded evaluation alone never closes it.
4. **Evaluate the actual portfolio jointly.** Respect its selection bindings. Find a concrete conflicting fiber/context or a witness failure, or prove determination. Treat source calls as reader capabilities with prices rather than silently including them in the passive view.
5. **Discharge or expose the search.** Check proposed primitive readers against their source denotations and cost recurrences. If a finite renderer/reader syntax and budget are supplied, enumerate that finite search space and use exact coverage/optimization after generation. If they are not supplied, return the exact information residual and the undecided reader-search region; do not claim impossibility of all geometric repairs. The concrete repairs in §§7–10 are separately derived and checked here.
6. **Stop only with the matching certificate.** Use finite saturation for the declared finite truth language, or exact primitive/witness equations plus induction for a whole symbolic scope. Record any deliberately excluded purpose or access. On revision, transport only under the proved source-and-selection isomorphism; otherwise rerun generation. Retain earlier proofs as certificates for their original scopes.

`emit_brief.py` implements the finite semantic-basis output: source parameters, generated question syntax, dependencies, concrete residuals and the separate reader obligation. Its unresolved renderer search is explicit. `design-brief.md` adds the proved path, codec, conic and wheel protocols to those returned obligations.

## 5. Witnesses require more than modal equivalence

Suppose `V(c)=d` and a task asks for a named value in `W(c)`. A printed answer depending only on `d` can be valid for every latent source selection exactly when

\[
\bigcap_{c:V(c)=d}W(c)\ne\varnothing.                  \tag{6}
\]

Necessity follows because the same printed value must lie in every set. Sufficiency follows by selecting an element of the intersection, provided the permitted reader can find and name it. An equivariant selection policy may impose an additional symmetry constraint; the method may instead return the whole family rather than choose an unsupported distinguished element.

For an **exact list** of named alternatives, require `W(c)=W(c')` throughout the portfolio fiber. Bisimulation only gives agreement of reachable classes and can establish `∀c ∃w`; it need not establish the `∃w ∀c` required by (6). A two-state identity relation already demonstrates the difference: each state has a successor, but distinct states have no common named successor.

There are two ways to close a witness requirement tied to an actual input, and a separate rule for fresh-explanation tasks:

1. Add enough retained data for a uniformly valid named choice/list.
2. Permit and price a source operation that creates a valid selected successor from the actual selected input, retaining its handle.
3. If the task already asks for a **fresh hypothetical explanation** of observed parameters, explicitly rebind to one. For an actual-witness task this changes the brief and leaves the original task unmet; it is not a repair of that task.

The canonical history `A^mB^n` uses option 3. The recorded path uses option 1. A linked sensor singleton recovers the actual setting only when the readings are known to come from that actual common selection. A raw arbitrary pair of typed numbers is only a proposed reading until feasibility is proved.

## 6. Transport, law changes and effective limits

**Transport proposition.** A bijection on native values that preserves and reflects the admitted relations, readings and named provenance transports every generated use, its answer and its semantic certificate. A reader-cost claim also requires an implementation of that translation with a counted cost. Proof is induction over §2. A mere surjective quotient supports only those requirements invariant on its fibers; it cannot transport an erased historical answer.

Renaming events, coordinates or finite state IDs is harmless when the bindings and operations are translated. Adding commutation, identifying sensor centers, detaching linked selections, or changing the purpose is not such a renaming. The reruns are tabulated in `design-brief.md` and checked in `run_all.py`.

There cannot be a terminating exact classifier for every effective source even for one fixed elementary question family. Given a machine index `e`, define the total computable reading `f_e(0)=0` and `f_e(n+1)=1` if machine `e` halts within `n` steps, and `0` otherwise. Give the portfolio a constant display and ask to read `f_e` at any selected natural number. The display determines every answer exactly when the machine never halts. An algorithm deciding that condition for all `e` would decide halting. Thus the general method is an effective syntax enumerator and proof/counterexample search; finite models terminate, and infinite scopes need certified normal forms or local invariants as supplied here. An unresolved search record must identify its remaining class or bound.

This effective limit does not make the finite method partial, and does not weaken the infinite proofs below. It explains why the output format admits explicitly open search regions instead of claiming universal automatic completion.

## 7. Native constructors: event histories

### 7.1 Free histories and forward completion

Start from `ε` and right-extension constructors `addA(w)=wA`, `addB(w)=wB`, with no equations. The initial algebra is `W={A,B}*`. Alternatively, start with binary concatenation, unit and associativity: flattening terms is a verified bijection to words and preserves extension and counts. The use of the initial algebra, rather than an arbitrary model of these symbols, supplies unique constructor decomposition.

Let `C(w)=(#A(w),#B(w))`. Induction on `z` proves

\[
C(wz)=C(w)+C(z).                                      \tag{7}
\]

Counts therefore close the entire append/read/save/reselect scope, with any finite number of handles and arbitrarily many finite additions. The reader increments the appropriate counter and retains the handle/counter map. Independent handles can be read together; aliases retain the same value. Native word equality, actual rewind and chronology tests are not in this forecasting scope.

Given requested totals `(m,n)`, a possible history exists exactly for `m,n∈ℕ`; `A^mB^n` is an explicit witness. An explicit word costs `m+n` output letters. Printing the expression alone counts as compressed output and requires a decoder before individual events can be inspected.

### 7.2 Actual rewind generates a different requirement

For nonempty `we`, define `δ(we)=w`. The two words `AB` and `BA` have equal counts and predecessor counts `(1,0)` and `(0,1)`. Thus the generated use `C(δ(h))` defeats counters for an actual selected history. Across all histories with totals `(m,n)`, the possible predecessor-count answers are exactly

\[
\{(m-1,n):m>0\}\ \cup\ \{(m,n-1):n>0\}.             \tag{8}
\]

Equation (8) settles a different request: what could precede some compatible history? At `(1,1)`, either answer is possible; neither is the actual selected answer without chronology. Every predecessor has total size `m+n−1`, conditional on nonemptiness. At the origin there is no predecessor.

With a last-`k` panel, take

\[
w_k=ABA^k,\qquad z_k=BAA^k.
\]

Their counts and suffixes agree. After `k+1` actual deletions, their counts are `(1,0)` and `(0,1)`. The generator admits this context for every `k`. A suffix refreshed by source-side undo can reveal the difference earlier; its refresh depends on further provenance and must be counted. No claim that `k+1` is the earliest separating transcript under such additional access is needed.

### 7.3 The residual has a tight information price

At fixed totals `(n,n)`, all `binom(2n,n)` words must have different retained states if arbitrary actual rewind is supported without further source access. Otherwise two equal retained states would produce equal complete rewind count transcripts. Consecutive count differences recover each deleted letter and hence the original word, a contradiction.

Consequently a fixed-width retained state needs at least

\[
\left\lceil\log_2 {2n\choose n}\right\rceil           \tag{9}
\]

bits beyond the fixed counts. This is a state-count statement, not an assertion about unconstrained variable-length non-prefix encodings. The elementary bounds `2^(2n)/(2n+1) ≤ binom(2n,n) ≤ 2^(2n)` show linear growth without needing an asymptotic estimate.

If a length-`k≤2n` suffix with `p` letters `A` is retained, the remaining prefix has exactly `binom(2n−k,n−p)` possibilities. Maximizing over legal suffixes gives `binom(2n−k,floor((2n−k)/2))`. A fixed `k` therefore leaves unbounded additional information cost.

The bound is attainable as information. Recursively rank words with last-`A` words first, and put

\[
T(m,n)=\begin{cases}{m+n-1\choose m-1}&m>0,\\0&m=0.\end{cases}
\]

For `0≤r<binom(m+n,m)`, the last letter is `A` when `r<T(m,n)` and `B` otherwise. Pop changes the rank to `r` or `r−T(m,n)`, respectively. Appending `A` retains the rank; appending `B` adds `T(m,n+1)`. Pascal's identity proves the two block lengths and the bijection by induction. `histories.py` implements the complete codec. If `B(L)` prices an exact binomial calculation with arguments at most `L`, encoding costs at most `O(L B(L)+L²)` bit operations with the direct recurrence, and a pop costs `O(B(L)+L)`; source reads and integer validation are included in that conservative tariff. A Pascal table is an alternative preprocessing/storage trade-off. This symbolic repair is not disqualified for failing to look like the preferred diagram.

### 7.4 A geometric repair and its unbounded certificate

Map `A` to a directed unit east edge and `B` to a directed unit north edge, starting at `(0,0)`. Draw the actual chronological path and keep a pointer to its selected prefix. Each edge raises the coordinate sum by one, so every noninitial selected vertex has exactly one predecessor **along that selected path**. Its incoming edge direction identifies the erased event; its previous endpoint gives the predecessor totals. This derives a geometric inspection rule for every finite word.

The hypotheses are directed unit steps, a known start, retained edge order and a retained path/prefix identity. Overlaying the two paths `AB` and `BA` while retaining only their common endpoint violates the last hypothesis and gives two possible incoming directions. A grid showing all possible paths also does not select the actual one.

Building the path reads all `L` event symbols and writes `L` edges: `O(L)` word operations, or `O(L log(L+2))` bit work with explicit integer coordinates. The finished pop costs one edge inspection, one cursor move and one counter decrement; integer updates cost `O(log(L+2))` bit operations. A single path has `L` edges and `L+1` vertices; its event sequence uses `L` bits before cursor/index data. Branching persistent histories need stored parent references or an equivalent codec, charged separately. A scrolling display is valid if it retains the full sequence and stable cursor; a fixed suffix that discards the rest is not.

Induct on scripts built from append, actual pop, totals, save, reselect and fork. The path denotes the exact word at every prefix of the script; saved handles retain the corresponding path/prefix reference. Every primitive preserves that invariant. Theorem 2 therefore covers every such finite script at every finite length, including branching and reuse. This is uniform coverage, not a search cutoff.

**Reading transcript.** The unfamiliar path `BABBA` ends at `(2,3)`. Inspect the selected incoming horizontal edge and move to `(1,3)`. Save that prefix. Its incoming edge is vertical, so one more pop gives `(1,2)`. Reselect the saved prefix: it still denotes `BABB` at `(1,3)`. Append `B` there to obtain a new selected history `BABBB` at `(1,4)`. No step replaces the actual prefix by an arbitrary history with those totals.

![Recorded history, indistinguishable counts, and quotient predecessor alternatives](figures/histories.svg)

### 7.5 Change the law: adjacent unlike events commute

Now impose `uABv=uBAv`. Every exchange preserves counts. Conversely, repeatedly replace an adjacent `BA` by `AB`. The number of earlier-`B`/later-`A` pairs decreases, so the process terminates at `A^mB^n`. Thus count equality is exactly source equality; the quotient is `ℕ²`.

Actual last-event deletion does not descend: `AB=BA`, but deleting their final letters yields unequal quotient states. The demand for the particular historical last event **ceases to refer to a fact of this source**. A named derivation would be additional source data; a chart or canonical normal form cannot supply it.

The exact inverse-construction relation is

\[
\operatorname{Pred}(m,n)=
\{((m-1,n),A):m>0\}\cup\{((m,n-1),B):n>0\}.           \tag{10}
\]

The last label is forced only on a nonzero axis. After exactly `j` possible removals, the remaining pairs are

\[
P_j(m,n)=\{(m-r,n-j+r):
\max(0,j-n)\le r\le\min(j,m),\ r\in\mathbb Z\},       \tag{11}
\]

for `0≤j≤m+n`, and empty otherwise. Necessity counts removed letters. Sufficiency removes `r` letters `A` and `j−r` letters `B` in any legal order. Geometrically these are the lattice points on `x+y=m+n−j` in `[0,m]×[0,n]`.

For several readings along **one removal branch**, let `r_i` be the number of removed `A`s at increasing depth `j_i`. In addition to (11), require

\[
0\le r_{i+1}-r_i\le j_{i+1}-j_i.                     \tag{12}
\]

These constraints are necessary and sufficient: concatenate segments with the prescribed removed-letter counts. From `(2,2)`, remaining `(2,1)` at depth 1 and `(0,2)` at depth 2 are separately attainable, but cannot be readings of one branch. Independent branches need only their separate endpoint constraints.

Counters with the exact possible-removal arrows close arbitrary finite additions, possible-removal selection, count tests, saved selections and reuse on this quotient. The proof is again Theorem 2 on exact coordinate pairs. If the reader later asks which branch was chosen in an earlier interaction, retain that interaction record; it is not an intrinsic past of `(m,n)`.

Finally, `ℕ²` is a second model of the original constructor signature in which `addA(0,1)=addB(1,0)`. It disproves transport of free-constructor unique decomposition to arbitrary models. Freeness or a named witness is an essential hypothesis.

## 8. Native constraint model: calibration

### 8.1 Domain and verified translation

Interpret the continuous source as `X=I=[L,U]⊆ℝ`, with rational endpoints, rational centers `a,b`, and `[-2,2]⊆I`. The exact executable specialization instead uses `X=I∩ℚ`. The distinction matters for single-sensor readings such as `x²=2`. Rational centers also ensure that reflection preserves rationality when applying the rational-domain criterion. The algebraic identities themselves remain valid for arbitrary real centers under an exact-real parameter contract.

Start from the native constraint model

\[
M_{a,b}=\{(x,u,v):x\in X,\ u=(x-a)^2,\ v=(x-b)^2\}.   \tag{13}
\]

The projection to `x` is a bijection with inverse `x↦(x,(x−a)²,(x−b)²)`. It preserves and reflects the sensor graphs, interval constraints, source-value equality and specified actual selections. Thus graph inverse images, same-selection joins and subsequent binds have exactly the semantics of §2. This verifies the translation for the claimed uses; a finite numerical fit would not do so.

The setting is a numeric value, not an experiment's serial identifier. If two trials at the same setting must be distinguished, add trial identifiers and retained trial records to the source. No sensor theorem here recovers such an absent identifier.

### 8.2 Exact linked relation, witness and refusal

Let `d=b−a≠0`. Subtracting the two equations gives

\[
u-v=2dx+a^2-b^2,\qquad
x_0=\frac{u-v+b^2-a^2}{2d}.                           \tag{14}
\]

The exact joint attainability criterion is

\[
(u-v+d^2)^2=4d^2u\quad\land\quad x_0\in X.             \tag{15}
\]

When (15) holds, the entire linked fiber is `{x₀}`.

**Proof of sufficiency as well as necessity.** A source setting satisfies `u−v+d²=2d(x−a)`, proving necessity. Conversely `x₀−a=(u−v+d²)/(2d)`, so (15) gives `(x₀−a)²=u`. Subtracting `2d(x₀−a)−d²` then gives `(x₀−b)²=v`. The interval test gives legality, and (14) forces uniqueness. With rational parameters and proposed rational readings, `x₀` is rational automatically. Thus no extra rational-square test is needed in this distinct-center joint case. ∎

For `a=0,b=1`, this becomes

\[
(u-v+1)^2=4u,\qquad x_0=(u-v+1)/2.                    \tag{16}
\]

Each reading `u=v=1/4` is individually ambiguous:

\[
f_0^{-1}(1/4)=\{-1/2,1/2\},\quad
f_1^{-1}(1/4)=\{1/2,3/2\}.
\]

Their intersection is `{1/2}`. These two panels jointly discharge recovery although neither does alone. Requested `(u,v)=(0,0)` is refused: (16) would require `1=0`. Each coordinate separately is attainable, at `0` and `1`. With independent selections, the same request has the source witness `(x₁,x₂)=(0,1)`; the two `1/4` readings have four ordered-pair explanations. Detaching the link therefore changes the requirement rather than merely rearranging the page.

### 8.3 Derived geometry and an unfamiliar reading

Draw the legal conic arc

`Γ = {(u,v): (u,v)=((x−a)²,(x−b)²), x∈I}`

and the calibration rail. The coordinate `u−v` varies affinely with `x`, by (14). A constant-difference line meets the unrestricted conic in exactly one setting; the legal-interval restriction can remove it. Construct the candidate with the affine difference scale and compare its plotted point with the proposed reading. Incidence with the restricted arc is equivalent to (15), not a label asserting a solver verdict.

Alternatively, on a common setting rail mark the clipped points `a±√u` and `b±√v`. Coincidence of rail marks is exactly the same-selection intersection. If the panels are independent, keep two bindings and the ordered pairs of marks; screen coincidence alone does not assert source equality.

For exact rational inputs, a reduced nonnegative `p/q` has a rational square root exactly when both `p` and `q` are integer squares. A reduced rational root `r/s` squares to the reduced fraction `r²/s²`, proving the test. `sensors.py` checks it with integer arithmetic. In the real model, the root exists for every nonnegative reading, subject to interval clipping. Constructing real one-panel menus requires an additional exact nonnegative-root operation, equivalently the appropriate exact line–parabola intersection; field arithmetic and incidence comparison alone do not construct it. This stronger root allowance is not needed by Theorem 3.

**Transcript, not used to choose the repair.** Request `(u,v)=(4/9,1/9)`. The first rail marks `−2/3,2/3`; the second marks `2/3,4/3`. Their common mark is `2/3`. The conic check reads `u−v+1=4/3`, whose square `16/9` equals `4u`. Save the selected explanation, apply the legal change `x↦x+1/3` to a new handle, and read `(1,0)`. Reselect the saved handle and recover `(4/9,1/9)`. If the original readings were measured at the actual named setting, uniqueness also identifies that actual setting. A merely proposed request does not assert that a measurement occurred.

The nearby request `(4/9,4/9)` has separate rail marks but no coincidence: the residual in (16) is `−7/9`. Independent panels can realize it, for example at `(2/3,1/3)`.

The hypotheses are scalar settings, known centers, exact sensor laws, same selected setting and exact-coordinate operations. Reuse of (14) at `a=b` divides by zero. A two-dimensional source is another nearby failure: squared distances from `(0,0),(1,0)` give `(13/16,13/16)` at both `(1/2,3/4)` and `(1/2,−3/4)`. The scalar curve must not be transported to that source.

The figures illustrate these derived relations. Their finite pixels alone do not decide arbitrary exact equality. The direct exact-diagram allowance includes affine coordinate construction and exact coordinate/incidence comparison, with arithmetic charged. A symbolic implementation of (14)–(15) is also an admitted solution. This is not a claim that the diagram beats that decoder.

![Sensor fibers and their linked-reading conic](figures/sensors.svg)

### 8.4 Changed laws and exact recoverability

For a single center `c`,

\[
(x-c)^2=(y-c)^2\iff (x-y)(x+y-2c)=0.                 \tag{17}
\]

The fiber is the clipped reflection pair. On an interval, the reading recovers every setting exactly when the interval is wholly on one side of `c`, allowing the endpoint: `U≤c` or `L≥c`. If the interval extends strictly to both sides, a sufficiently small nonzero reflected pair lies in it. For an arbitrary domain, the exact condition is absence of a distinct pair `x,2c−x` in that domain.

| Source/portfolio change | Exact inverse | Consequence |
|---|---|---|
| `a≠b`, linked panels | Empty or `{x₀}` by (14)–(15) | Every selected numeric setting is recoverable |
| `a=b=0`, both signs allowed | Empty unless `u=v≥0`; then `{−√u,√u}∩X` | Actual recovery fails whenever both distinct signs survive |
| Same law, restrict `x≥0` | Empty or `{√u}` | One sensor recovers the setting |
| Original centers `0,1`, restrict `x≥0` | Formula (16); `u` alone is injective | Second sensor is unnecessary for information, but can still be a requested check |
| Repeat `u`, or add `αu+β` with known `α≠0` | Same fibers as `u` | No new semantic distinction; unit-conversion costs can change |

For rational settings the single-center rows also require a rational root. At `u=0`, the single-center fiber is a singleton if the center lies in the domain. At the boundary or on an asymmetric interval, a reflected alternative may be clipped away. Pointwise recovery is exactly singleton-fiber recovery; it need not agree with global recovery over the whole interval.

With only `u=1/4`, the possible `v` readings are `{1/4,9/4}`. Some explanation has `v=1/4`; not every explanation does. Every explanation has `v≥1/4`. None of these statements identifies the actual chosen branch. An exact all-alternatives menu closes that explanation brief and leaves actual-setting recovery open where two settings remain.

Adding actual signed adjustment generates a new context even with unchanged panels. At equal centers, `−1` and `1` both read `1`, but after `x↦x+1` they read `0` and `4`. Thus alternatives alone do not close the actual-continuation brief. More generally, a reflected pair `a±r` after `T(x)=cx+d` has square-reading difference

\[
4cr((c-1)a+d).                                      \tag{18}
\]

Where both actions are legal, reflection invariance requires this difference to vanish. Legality itself must also agree if the purpose asks whether the action is enabled. Equation (18) is a concrete consequence for a new design choice: retain a sign, add a different-center sensor, restrict the source/actions, or choose a possible-outcomes purpose. These are different briefs or different repairs, not interchangeable answers to one actual-history question.

### 8.5 A second model before the class theorem

Check `a=−1,b=2,x=3/2`: readings are `(25/4,1/4)` and (14) gives `(25/4−1/4+4−1)/6=3/2`. The arbitrary-parameter proof is the identity calculation in §8.2, whose polynomial parts are independently normalized by `sensors.py`. The second model is a cross-check; it is not the proof of the class theorem. The equal-center and two-dimensional models identify essential hypotheses.

Changing coordinates to `z=2x+3`, translating the interval and writing the sensors as `((z−3)/2−a)²`, gives an isomorphic source. The action `x↦cx+d` becomes `z↦cz+2d+3(1−c)`. All semantic requirements transport by §6; conversion costs are additional if the reader must perform them.

## 9. Complete infinite calibration scopes

### 9.1 Exact rational scripts, including finite alternatives

Before any repair, declare the following syntax: every inverse selection has a nonempty finite list of sensor-equality constraints; reads and numeric parameters are exact rationals; subsequent commands may save/alias, make an independent inverse selection, choose one explanation, apply a rational affine map with an interval guard, filter by finite Boolean combinations of equality/order/range tests, ask possible/all questions, and reuse earlier handles. Explicit actual-value declarations are additional source witnesses, not conclusions of choosing an explanation.

There is no bound on finite script length, rational precision or number of saved handles. A type checker verifies this grammar before execution. Every inverse contributes at most two candidates, so every finite script has a finite tuple relation. The `inverse` command keeps previous assignments in each row. A new inverse with constant inputs supplies an independent Cartesian extension; a condition on an existing handle restricts the same bound value. The at-least-one-equality restriction is syntactic and does not depend on the final drawing.

The local fiber proofs, exact affine laws, exact comparisons and finite quantification satisfy Theorem 2. Hence the rail/conic interface with exact arithmetic and retained finite menus covers **every** such script for the explanation purpose. For an actual-setting task, it also needs a singleton actual observation fiber or separately supplied actual source data. Equal-center menus therefore do not silently gain actual-sign recovery. An unanchored request for every rational setting in the interval is outside this finite-list scope; it is not returned as a spurious finite menu.

The executable `sensors.py` validates and executes this grammar. It is a complete symbolic decoder under its stated input contract. Running it on a supplied actual coordinate uses that coordinate as additional input; it does not prove that a one-sensor panel exposed it.

Let `N_i` be the candidate row count before command `i`, `A_i` the size of its expression/predicate syntax, `r_i` the number of retained bindings, and `C(B_i)` a bound for exact arithmetic and comparisons at the actual operand sizes. Allowing for the supplied interpreter's dictionary copies and output sorting, a conservative execution bound is

\[
O\left(\sum_i N_i\bigl(A_i+r_i+\log(N_i+1)\bigr)C(B_i)\right)
\]

plus validation and serialization. Explicit row storage includes all retained coordinate bits. After `k` independent two-point inverses there can be `2^k` rows; explicit listing necessarily writes them. Noninjective affine updates retain the old handle in each row, so later reuse does not lose its branch correlation.

### 9.2 A declared continuous scope

For literal continuum coverage, independently declare this narrower purpose grammar: every inverse request specifies **both slots** of the source's two-sensor observation tuple. Other constructors are sensor read, guarded rational-affine setting changes, finite Boolean combinations of exact equality/order/range tests, saving/reusing handles, independent inverse binding and candidate selection. The source is all of the real interval `I`, with distinct centers. The both-slot rule is a disclosed way of asking questions, fixed before the chart is drawn.

The reader allowance is exact ordered-field arithmetic, exact comparisons, exact affine coordinate operations and the derived conic incidence rule. This is an exact-real mathematical interface. It is not a Turing algorithm for arbitrary noncomputable real inputs, nor a claim about naked finite-pixel inspection.

**Theorem 3.** The linked conic/rail portfolio and retained handles cover every finite script in this continuous grammar, uniformly over every real source setting and every real request parameter.

**Proof.** Initialize each actual selected handle from its measured linked pair using (14)–(15); correctness of the source measurement makes the recovered singleton its actual numeric setting. An explicitly supplied actual coordinate is an alternative extra input, not needed for this initialization. Every proposed inverse likewise has zero candidates or the unique `x₀` in (14), accepted exactly by (15). No square-root operation is required. Reads, affine maps and interval guards have their stated exact semantics. Each independent inverse extends a retained row by zero or one value. Each Boolean test is an admitted exact comparison. Save retains the earlier value even after a noninjective map creates a later handle. Thus the assignment relation is always empty or a singleton, and Theorem 2 applies to arbitrary finite length. ∎

For `m` commands and `A` total predicate/expression nodes, this takes `O(m+A)` exact scalar operations and at most `O(m)` stored scalar bindings, plus input/output. This is a scalar-operation count, not the total runtime of the supplied dictionary-copying interpreter; an append-only binding store attains it without repeatedly copying the earlier bindings. Over rationals, replace unit scalar operations by their bit costs. The same arithmetic algorithm works over any ordered field containing the parameters; `sensors.py` is an executable exact-rational specialization. The proof of Theorem 3 is algebra and induction, not extrapolation from that executable's tests.

The source schema has two degree-two equations, one interval constraint and four rational parameters. Its encoded size is linear in the total parameter bit length. Preprocessing computes `b−a`, its square and the affine inverse coefficients with a constant number of rational operations. Neither an infinite lookup table nor a copied list of real settings is hidden in the portfolio.

## 10. Independently selected input and a withheld prediction

### 10.1 Admission and commitment

A separate analyst selected the source and wrote the expected requirement before seeing the implementation. The native input, admission contract and expected-file hash were fixed first. The generator and its output were then hashed before that expected file was revealed. The record is in `inputs/blind_commitment.json` and `evidence/generator-before-reveal.json`. This is a local held-out demonstration, not a statistical claim about general design performance.

The native source is `Tag={L,R}`, `Detent=ℤ/4ℤ`, with states `(t,p)`:

\[
\begin{aligned}
\operatorname{advance}(t,p)&=(t,p+1\bmod4),\\
\operatorname{release}(t,p)&\in\{(t,0),(t,1)\},\\
\operatorname{lamp}(t,p)&=0\text{ for }p=0,1;\quad1\text{ for }p=2,3.
\end{aligned}                                                   \tag{19}
\]

The input has eight states and 24 native transition edges. Its table translation sends `(L,p)` to `Lp` and `(R,p)` to `Rp`; this is a bijection preserving and reflecting both native relations and the lamp.

The partial portfolio has the exact lamp and an opaque persistent selection handle. Prospective questions must be answered before actuating the source. There is no free source simulator. The initial purpose admits lamp tests, the two commands, reverse explanations, finite possible/all questions and saved selections. It does not read tags or compare independent settings for native identity. Actual release outcomes and past executions are not supplied unless explicitly retained. These are all admission choices, not inferred missing requirements.

### 10.2 Generated requirement and repair

The unchanged engine returned the separating use

`may advance (read = 0)`

on `L0,L1`, both displaying `0`, with answers true and false. Since `advance` is deterministic, this is the prospective next-lamp question. Refinement went from two lamp classes to four detent classes and then stabilized:

`{L0,R0}`, `{L1,R1}`, `{L2,R2}`, `{L3,R3}`.

This matched the withheld prediction. No missing detent predicate was passed to the generator.

A repair draws a directed square for phases `0,1,2,3`, labels their lamps `0,0,1,1`, and couples a pointer to the actual detent. This coupling obtains new native phase information; it cannot be guessed from the old lamp. Advance follows one directed edge. Release displays the two legal destinations `0,1`; an actual release must retain its actual successor pointer if that branch is later queried.

An alternative repair adds a preview lamp for one advance on the **same selected setting**. The ordered current/preview pairs are `00,01,11,10`, so they distinguish the four phases. They use two bits of informative reading. An independent preview does not work: current `0` at phase `0` and preview `1` from another setting can imitate the common-selection pair `01` even though the first setting is not phase `1`.

### 10.3 Scoped completion and transcript

The map `(t,p)↦p` preserves the lamp and has exact successor-class sets for advance, release and both converse relations. Thus Theorem 1 proves all finite lamp/command formulas correct on the four-node diagram. The distinction between any two phases is visible in the two-reading trace `(lamp(p),lamp(p+1))`; the four traces are different. Four classes are therefore necessary and sufficient for this purpose.

For arbitrary finite collections of saved handles, retain a phase per handle and every commanded binding relation. Native tag equality and raw tagged witnesses remain excluded. Coordinate-wise binding preserves all admitted readings; the register version of Theorem 2 proves composition/reuse. The executable also checks two-register instances. This completion is about lamp behaviors and phase alternatives, not naming a raw tagged predecessor of an unknown-tag actual input.

**Transcript.** Read the coupled pair `(1,0)`, locating phase `3`. Advance along the square to phase `0`, with pair `(0,0)`. A possible release has phases `{0,1}`, so the current lamp is universally `0`; after one further advance both lamp values are possible. If an actual release pointer is retained at phase `1`, its next lamp is `1`. The two-phase highlight alone does not record that actual choice.

A four-node diagram has four advance edges and eight release incidences. One actual advance is one edge-following act. Evaluation of a finite formula of length `m` by explicit four-bit sets takes `O(m)` bitset operations with a fixed constant graph size; reverse explanation also uses the stored edges. This is a symbolic/assisted-reader allowance, not a claim that arbitrary formulas can be read in one glance.

![Coupled phase pointer and exact linked preview readings](figures/cams.svg)

### 10.4 New capability, old proof and a correction to the withheld text

Adding a preview after two advances makes a three-panel joint request explicit. The common-selection triples are exactly `001,011,110,100`; independent settings realize all eight bit triples. The old one-preview proof is retained by projecting away the new panel. The new reading is already derivable within the fully completed phase-command scope, so its requirement is marked **derived**, not credited as new independent information merely for adding a symbol.

The withheld note asserted too strongly that every pair projection was unrestricted. That assertion was detected on review: the first and third readings are always opposite. Pairwise checking of those two panels already rejects `000`. The immutable withheld file is preserved for the commitment audit; this report and the executable correct the assertion. The core withheld discriminator and four-class prediction are unaffected.

For a capability that genuinely enlarges an earlier usable scope, start instead from the one-sensor explanation portfolio in §8, and add a second-center panel **and common-selection linking**. The old single-fiber proof survives by projection. A same-selection intersection and singleton recovery become usable, as shown by `u=v=1/4`. If the earlier grammar had no linked panel, the new joint use is a declared grammar extension; if it already admitted the hypothetical joint request, the new capability discharges its existing residual. Both bookkeeping choices retain the earlier certificate.

### 10.5 Purpose-dependent residual and a second cam model

Custody asks for the actual tag `L` or `R`. All lamp-command continuations preserve tag symmetry, so the phase wheel and coupled lamps leave this requirement open. A readable tag, or a previously named tag in the input contract, supplies the needed extra information. Whether custody belongs in the brief is a purpose decision. It is not solved by naming the phase, and it does not invalidate the earlier behavioral completion.

Likewise, asking the actual predecessor of a release without a retained execution record is not answered by a set of compatible predecessors. A protocol that promises retrospective actual execution must retain those records.

Before transporting the four-phase calculation to a cycle family, the executable also checks a five-detent model with lamp pattern `00111`. Its five cyclic reading traces distinguish the five phases. The general claim is stated with its actual hypothesis: two phases of a deterministic cycle are equivalent for all future lamp readings precisely when their cyclic lamp sequences agree. Proof: disagreement supplies a finite advance context; agreement preserves every forward continuation. Converse advance is another cyclic shift. A release relation can split those classes further if its successor-class sets differ. Thus neither four classes nor tag irrelevance is asserted for arbitrary new command laws on the basis of one model.

## 11. What transfers beyond the controls

The transfer is the typed fiber/image calculation, contextual refinement and local-protocol induction. The native history adapter supplies constructor graphs and counts; the native sensor adapter supplies graph relations justified by (13). Both feed the same operations of §2 and the same kernel/counterexample condition. The finite engine has no history, calibration or cam branch. Domain code evaluates laws; it does not decide which requirement is missing.

The earlier linked-view work studies closure after specifying a reading language ([Q11](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e4537b4/archive/docs/research/addressed/Q11.md)). The action-view work explicitly separates bounded synthesis, command effects and retained witnesses ([Q128](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e4537b4/archive/docs/research/addressed/Q128.md)). The finite-model menu result searches a stated graphical family, while the finite-model choice analysis distinguishes model-specific definability and meaningful design choices ([menus](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/archive/docs/research/addressed/finite-model-menus.md), [choices](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/archive/docs/research/addressed/finite-model-choices.md)). The supplied-task engine takes task-answer tables and reader families as inputs ([engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b25227/tools/engines/task_carrier_synthesis)).

Here the parameters those baselines need are produced by an explicit purpose grammar on native source graphs: direction of use, register identity, simultaneous bindings, concrete finite separating contexts and normal-form families. The consequence is operational. A suffix repair fails because closure generates deeper rewind; a duplicated sensor is redundant because its fibers coincide; a linked nonconcentric sensor resolves a singleton fiber; the unseen cam requires detent information but not tag information. Theorems 1–3 connect that generation to combined discharge and the precise stopping rules.

No optimal geometry is inferred without a specified renderer and reader tariff. The returned alternatives include a full path, a dense symbolic rank, exact sensor algebra, relation diagrams and a source solver where it is allowed. Their mathematical sufficiency and priced inspection are reported separately.

## 12. Completion ledger

| Request in Q141 | Resolution |
|---|---|
| Generate a revisable family without a supplied missing-task checklist | §§1–3; generic executable and brief |
| Different purposes on the same source with a consequential case | §§1.2, 8.4, 10.5 |
| Exact instances, continuations, simultaneity and selection changes | §2 grammar, register compiler, §9 script recognizer |
| Actual witness / possible explanation / all explanations | §§2.3, 5, 7.2, 8.4 |
| Dependencies and joint discharge | §3, sensor intersection, brief table |
| Concrete residual repaired on that same use | History path; linked sensors; cam advance witness |
| Geometric family rule, hypotheses and invalid nearby use | §§7.4 and 8.3; figures |
| Unfamiliar reading transcript | §§7.4, 8.3, 10.3; executable transcripts |
| Scope recognizable before repair and closed under reuse | §§2, 4.3, 7.4–7.5, 9 |
| Symbolic decoder/source copy/original solver counted | §§4.4, 7.3–7.4, 8.3, 9 |
| Full history controls, including commutation | §7 |
| Full calibration controls, including a continuous completion | §§8–9 |
| Same mathematical step in both native descriptions | §§2, 4, 11 |
| Generator/equation start and verified model translation | §§7.1, 8.1 |
| Further model before class transport | §§7.5, 8.5, 10.5 |
| Presentation, law, link and purpose reruns | `design-brief.md`; executable evidence |
| Added meaningful joint capability, old proof retained | §10.4 |
| Independently chosen input with expectation withheld | §10.1–10.2; hash commitments |
| Repair, scoped completion and purpose-dependent decision | Path/conic/wheel certificates; custody and actual-provenance decisions |
| Procedure, independent checker, figures, costs and source sizes | `code/`, `figures/`, `evidence/`, §§4.2, 7.3–7.4, 9, 10.3 |

The remaining choices are explicitly returned design choices: whether to admit actual provenance, signed actuation, custody, additional source access or a stronger reader allowance. They are not unproved obligations in the certified scopes. For a new effective source outside the finite or proved symbolic cases, the method reports its exact unclosed search region rather than declaring a failed search to be completion.
