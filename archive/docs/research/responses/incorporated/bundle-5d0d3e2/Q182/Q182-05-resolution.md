# Q182-05 — A constructive method for choosing a finite visual proof

**Resolution:** a designer can discover a proof plan and its visible realization by exact search over a fixed grammar of locally checkable diagram operations. The starting range is specified by native finite syntax, before the successful proof device is known. The construction below terminates on every input in that range, preserves the native dependencies, constructs a proof or counterstrategy, and chooses the least charged plan in the stated grammar.

This resolves the requested design decision for an explicitly bounded range. It does not claim arbitrary mathematical invention, discovery of new primitive inference rules, or an optimal picture for human readers. Those are different promises. The request expressly permits a bounded and expensive construction.

The complete implementation, formal proof, independent inputs, selected figures, failed variants, repairs, review records, and reproducibility commands accompany this report. Final figures are in `final/`; `demonstrations/` preserves the initial frozen artifacts and their provenance.

## 1. What the designer may bring

The native brief is a closed sentence

\[
Q_1x_1\cdots Q_nx_n\;\bigwedge_{j=1}^{k} A_j,
\qquad Q_i\in\{\forall,\exists\}.
\]

Every variable has a completely enumerated nonempty finite domain. Every atom is an explicitly enumerated finite relation on a stated subset of those variables. Its listed tuples are exactly its true tuples; absent tuples are false. A variable name identifies one binding everywhere it appears. Integer `1` and string `"1"` are different values.

The executable contract is **at most four variables, at most five atoms, and one to three values per domain**. Zero variables, zero atoms, nullary relations, false sentences, unused variables, and every quantifier prefix within these bounds are accepted. An empty conjunction is true. The mathematical construction also works for arbitrary finite numbers of variables and atoms and arbitrary finite nonempty domains; the executable limits give the concrete resource bounds established below.

Recognition checks syntax, binding, tuple arity, typed values, domain size, and these finite bounds. It does not recognize a theorem subject, test whether a preferred proof mechanism applies, or require the answer to be true. The executable does not accept a source program together with an unverified assertion that it terminates.

The quantifier prefix is the information contract. An existential choice may use previous universal values and previous choices. It may not use a later universal observation. This is a linear observation order. Arbitrary incomparable observation restrictions require an explicit strategy-entry translation that meets the same bounds, or fall outside this executable contract.

### Translation is work, not a supplied proof

If the user supplies an arithmetic equation, its translation into an atomic relation must be checked over every candidate tuple. For the independent examples below, that costs 54 arithmetic checks for the two modular equations and 81 checks for the balanced-ternary equation. These costs are included in the accounting. In particular, the second input's complete relation already enumerates all satisfying arithmetic tuples. The method does not claim to discover an algebraic derivation from that equation's prose.

The native relations are the only leaves. A relation computed by joining or quantifying several leaves cannot be inserted as an unexplained solved input. Every such derived relation retains its generating operation.

## 2. The mathematical choice and the visible choice are one search

The designer supplies neither a theorem-specific solver flag nor a proposed figure. The same recurrence chooses among these operations and their compositions.

| Native condition at a search state | Permitted operation | Required visible relationship | Mathematical warrant |
|---|---|---|---|
| Two current relations mention the same live variable | JOIN | Align identical values of every common coordinate; list all compatible row pairs | Both restrictions are assignments of the same native binding |
| Two live scopes are disjoint | PRODUCT | Display the two disjoint coordinate sets and every row pair | Tuple concatenation gives the Cartesian product |
| The next innermost variable is existential and all its constraints have been combined | EXISTS | One full domain-value grid against each surviving tuple; retain supporting row references | At least one marked value suffices for that tuple |
| The next innermost variable is universal and all its constraints have been combined | FORALL | Every domain-value column must be marked in the same surviving row | One fixed outer tuple works for every value of this variable |
| The next outer variable is processed by cases | CASE | Full declared domain, quantified branch rule, restricted native relations, and continuation references | Every branch for positive ∀ or negative ∃; one decisive branch for positive ∃ or negative ∀ |
| The next innermost variable appears in no current relation | VACUOUS | Its nonempty domain and the statement that its value changes no live condition | Quantification of a constant over a nonempty domain |

A PRODUCT after an outer substitution can be conditionally independent under that fixed substitution. It is not asserted to establish independence of the original unrestricted equations.

Each operation has a fixed SVG/table construction. A plan is consequently a finite composition of mathematical inferences and physical alignments, columns, or branches. The search is over those compositions. It is not a search over arbitrary artistic styles or pixel layouts.

### Search state

A state is \((\alpha,e,P)\), where:

- \(\alpha\) fixes an outer prefix of the native variables.
- \(e\) records how many variables have already been eliminated from the inner suffix.
- \(P\) is a partition of the original atom identifiers into factor bags.

A bag is a set of source atom identifiers, not a new native binding. Its relation is the conjunction of those atoms, restricted by \(\alpha\), with the eliminated suffix quantified in the original order. Every eliminated variable's complete original atom support must lie in one bag, unless that support was empty. Thus an existential variable cannot be projected independently from two constraints that both use it.

At every state, enumerate every merge of two bags, the legal next inner elimination, and the next outer case split. Recursively compute the truth and least charged continuation of each move. An all-required CASE sums all its branch costs; a decisive CASE chooses the cheapest decisive branch. The recurrence computes the verdict itself. The independent native-game evaluator is used only for checking.

Select minimum charged cost, then minimum number of operation nodes, then canonical control serialization. No author intervenes to decide that this example is a matching problem, a linear-algebra problem, or a decomposition problem.

### Declared objective

For a relation \(F\) on scope \(S\), let

\[
T(F)=(|S|+1)\max(1,|F|),\qquad
V(S)=\prod_{x\in S}|D_x|.
\]

Native leaves are charged once. The additional operation charges are:

\[
\begin{aligned}
\operatorname{merge}(F,G,J)&=1+T(F)+T(G)+T(J)+2|J|+|S_F\cap S_G|,\\
\operatorname{elim}_x(F,G)&=1+T(F)+T(G)+V(S_F\setminus\{x\})|D_x|+|D_x|,\\
\operatorname{vacuous}(x)&=1+|D_x|,\\
\operatorname{case}_x&=1+|D_x|+
\sum_{v\text{ retained}}\left(\sum_F T(F|_{x=v})+C_v\right).
\end{aligned}
\]

Here \(C_v\) is the entire continuation cost of branch \(v\). Memoization saves computation, but repeated printed branches are still charged repeatedly.

This is an explicit **inspection-record objective**. It is not total pixel area, file length, or measured reading effort. The renderer also prints row identifiers, terminal verdict cards, explanatory text, and navigation that are outside this tariff. Those costs are disclosed separately through actual card counts, table-cell counts, file sizes, and the teaching/readback requirements below. Arbitrarily long native labels also have unbounded byte length; they are fully printed and escaped, not silently truncated.

## 3. Why the method succeeds before the proof kind is known

The complete proof is `Q182-05-discovery-theorem.md`. The essential argument is as follows.

**Local soundness.** Natural join is conjunction on one assignment, so common variable values must agree. Existential projection takes the union of a fibre; universal elimination takes its intersection against a fixed surviving tuple. A CASE is the native quantifier evaluated on its entire finite domain, retaining exactly the branches needed for its polarity. If \(x\) does not occur in \(G\), nonemptiness gives

\[
Qx(F(x)\land G)\iff (QxF(x))\land G.
\]

This identity justifies moving the next inner quantifier past unrelated factors. The support condition prevents its use when two separate factors still constrain that same variable.

**Termination.** Every recursive edge increases

\[
|\alpha|+e+(k-|P|).
\]

There are finitely many states. At the executable bounds there are at most

\[
\operatorname{Bell}(5)\sum_{\ell=0}^4(5-\ell)3^\ell
=52\cdot179=9{,}308.
\]

Each state has at most ten merge choices, one inner-elimination choice, and one outer-case choice. The factor tables have finite explicitly enumerable meanings.

**Completeness.** A legal fallback always exists: join every source atom, then eliminate the entire prefix from the inside outward. With no atoms, all variables are vacuous. Therefore the method cannot run out of proof ideas on a recognized input. It returns either a true certificate or a false certificate.

The fallback has charged cost at most **8,377**. Native leaves contribute at most \(5\cdot405=2,025\); four joins contribute at most \(4\cdot1,382=5,528\); the four inner eliminations contribute at most \(598+166+46+14=824\). Five full four-coordinate ternary relations attain this bound for the fixed fallback. The optimized certificate is no more expensive. This is not a bound of 8,377 pixels, characters, or human actions.

**Selection.** Every legal plan begins with one enumerated move. Its children cannot be cheaper than their recursively computed minima. Conversely, choosing those minimum children constructs a plan attaining the candidate cost. Induction over the increasing rank proves the recurrence selects the minimum in the fixed grammar and tariff. This is the mathematical design step used in both applications.

**Native evidence recovery.** Read the selected operations backward. Restrict a joined tuple to its two native scopes; keep identical values on their common coordinates. Select an existential support. For a universal fibre, follow the actual observed value while preserving the same surviving tuple. At cases, follow the actual opponent branch or the displayed winning choice. A false join selects a failing conjunct; a false universal fibre selects a failing value; a negative existential retains every possible choice. Irrelevant opponent values are observed and ignored, not replaced by a default.

Every selected value is consequently a function only of permitted earlier observations. At the root this yields a complete strategy or counterstrategy in the original native sentence. Enumerating all opponent-value tuples verifies the recovered policy and its dependency discipline independently.

## 4. Independent application A: compatible modular equations

The first independent brief states

\[
\forall a,b\in\mathbb Z_3\;\exists x,y\in\mathbb Z_3:
x+y=a\ \land\ x-y=b.
\]

The native atoms are the complete `sum(a,x,y)` and `difference(b,x,y)` relations. Each has nine true tuples. Neither is a supplied proof of their conjunction.

The planner chooses **JOIN first**. Both atoms use the same native \(x,y\); a separate solution of each equation would not establish simultaneous satisfaction. The JOIN panel aligns exactly that pair and lists every compatible row pair. It derives the following complete relation:

| a | b | x | y |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 2 | 1 |
| 0 | 2 | 1 | 2 |
| 1 | 0 | 2 | 2 |
| 1 | 1 | 1 | 0 |
| 1 | 2 | 0 | 1 |
| 2 | 0 | 1 | 1 |
| 2 | 1 | 0 | 2 |
| 2 | 2 | 2 | 0 |

The following CASE cards retain all three values of \(a\), then all three values of \(b\), and select permitted \(x,y\) values in each input branch. This proves all nine promised inputs. It does not require one pair \((x,y)\) to serve different \((a,b)\) inputs.

The actual first JOIN figure is `final/a-main-panel-01.svg`; the complete standalone figure sequence and conventions are `final/a-main-reader.html`.

At the root, JOIN followed by its best continuation costs **388**; CASE first followed by its best continuation costs **547**. The fixed full-join/inner-elimination fallback costs **530**. Inner elimination is initially illegal because both native relations still constrain the innermost variable \(y\). These costs and legality conditions, not a supplied algebraic device, select the displayed organization.

### Fresh consequences and altered premises

For \((a,b)=(2,1)\), the reader takes JOIN row `J7`, obtaining \((x,y)=(0,2)\). Its two source references are `L6` and `R3`. The same values satisfy \(0+2=2\) and \(0-2\equiv1\pmod3\).

For \((a,b)=(0,1)\), row `J1` gives \((2,1)\), with source references `L2` and `R5`. Both choices may depend on the observed \(a,b\); \(y\) may also use the earlier chosen \(x\).

In A-v1, the second equation becomes \(x+y=b\). The changed claim is false. Choose \(a=0,b=1\). No pair has a sum congruent to both 0 and 1. The figure first fixes those inputs, joins their incompatible relations, and displays the empty result; the subsequent negative existential evidence covers every \(x,y\) choice.

This also refutes the tempting inference “each equation separately has a solution, therefore their conjunction has a solution.” For these same inputs, \((0,0)\) satisfies the first equation and \((0,1)\) satisfies the second. They are assignments of different values to the repeated native variables, so they cannot serve as one witness of the conjunction.

In A-v2 the equations are unchanged, but the prefix is \(\forall a\exists x\forall b\exists y\). The claim is false. A figure-readable counterstrategy fixes \(a=0\), then chooses \(b=1\) if \(x=0\), and \(b=0\) if \(x=1\) or \(x=2\). If the sum equation holds, \(y=-x\), and the difference must be \(2x\); the selected \(b\) disagrees in every branch.

Moving the observation \(b\) before the choice \(x\) repairs the contract with cost one. Cost zero is the refuted original prefix, and the cost-one prefix is the proved main sentence. The repaired reader is `final/a-v2-repair-reader.html`.

## 5. Independent application B: a complete digit-case partition

The second independent brief states, for ordinary integer equality,

\[
\forall a,b\in\{-1,0,1\}\;\exists c,d\in\{-1,0,1\}:
a+b=3c+d.
\]

The single native atom is the complete relation of this equation. The planner chooses **CASE first**. The first card displays exactly three \(a\)-branches; each restricted relation lists all permitted \((b,c,d)\) tuples. The next universal case exhausts \(b\). The remaining cards select the native witness in each branch.

| a | b | c | d |
|---:|---:|---:|---:|
| −1 | −1 | −1 | 1 |
| −1 | 0 | 0 | −1 |
| −1 | 1 | 0 | 0 |
| 0 | −1 | 0 | −1 |
| 0 | 0 | 0 | 0 |
| 0 | 1 | 0 | 1 |
| 1 | −1 | 0 | 0 |
| 1 | 0 | 0 | 1 |
| 1 | 1 | 1 | −1 |

The coverage warrant is the exhaustive partition of the declared native input set, together with a permitted witness in every branch. No compatibility between two independent native equations has to be established. The actual first CASE card is `final/b-main-panel-01.svg`; the complete reader is `final/b-main-reader.html`.

CASE first costs **223**; inner EXISTS first with its best continuation costs **317**. The fixed inside-out fallback costs **365**. The same recurrence and the same tariff that selected A's JOIN now select B's input partition.

### Fresh consequences and altered premises

For \(a=b=-1\), the figure gives \((c,d)=(-1,1)\): \(-2=3(-1)+1\). For \(a=b=1\), it gives \((1,-1)\): \(2=3(1)-1\). The complete restricted native relation for the second input has exactly that one row, so it also warrants uniqueness. A positive existential verdict alone would not warrant uniqueness; the exhaustive native relation does.

In B-v1, the carry domain becomes \(\{0,1\}\). Choose \(a=b=-1\). For carry 0, the possible right sides are \(-1,0,1\); for carry 1 they are \(2,3,4\). None is \(-2\). This covers all six allowed existential pairs. Releasing observations cannot repair an unavailable negative carry. Restoring the declared carry value −1 produces the main sentence and its already constructed figure; that is a domain change, not a proof of the restricted-domain claim.

In B-v2, the prefix becomes \(\forall a\exists c\forall b\exists d\). Fix \(a=-1\). If \(c=-1\), choose \(b=0\); if \(c=0\) or \(c=1\), choose \(b=-1\). For each branch, no allowed \(d\) satisfies the equation. This counterstrategy uses only observations available at its moves. Moving \(b\) before \(c\) repairs the contract, and exactly one observation-release pair is necessary. The resulting figure is `final/b-v2-repair-reader.html`.

In B-v3, an additional native atom requires \(c=0\). The tempting inference “the inputs are balanced digits, so no carry is needed” is false: \(a=b=1\) would require \(d=2\), outside the domain. All three allowed \(d\) values fail; any \(c\ne0\) instead fails the added atom.

### The exact diversity demonstrated

A uses **compatibility plus complete input partition**. B uses **complete input partition alone**. Both selected proofs use the same 22 CASE operations and nine terminal assignments; A additionally uses one substantive JOIN. The difference is not two different semantics of universal quantification. The common-pair compatibility is necessary, as A-v1 proves, while B's one native relation has no such reconciliation obligation.

The examples therefore establish selection between these different required visible relationships. They do not establish discovery of a limiting argument, induction, a new algebraic invariant, or an unbounded carry theorem. The completeness theorem, rather than an exaggerated description of these examples, establishes coverage beyond them.

## 6. Missing information, false claims, and repair are different outcomes

For A-v2, the same available observation \(a=0\) is consistent with later \(b=0\) and \(b=1\). The first requires \(x=0\); the second requires \(x=2\). A choice made before seeing \(b\) cannot distinguish those situations. For B-v2, \(a=-1\) with later \(b=-1\) requires carry −1, while later \(b=0\) requires carry 0. These are explicit conflicting required choices at one observation history.

The additional interaction is concrete: reveal the second input before requesting the affected choice. The repair procedure enumerates interleavings that preserve the order among universal variables and among existential variables, permitting only adjacent releases \(\exists x\forall u\mapsto\forall u\exists x\). It charges reversed observation/choice pairs and runs the identical proof planner on each candidate. The two cost-one repairs above are minimum in this declared class.

If every universal observation is already available and a native input still has no permitted witness, more observation cannot help. A-v1, B-v1, and B-v3 are such mathematical/domain failures. The procedure proves that its observation-release class cannot repair them. It does not claim to have exhausted all possible premise changes.

The supplied compactness discriminator lies outside the executable finite syntax, but it tests the same distinction. Given finitely many sampled points in \((0,1]\), let \(a>0\) be the smallest sampled coordinate. The functions \(x\) on \((0,1]\) and \(\max(x,a)\) on \([0,1]\) give identical sampled heights. The first has no positive uniform lower bound; the second is everywhere at least \(a\). The sample display cannot distinguish the missing domain/coverage premise.

With the stated continuity, strict positivity, and compactness assumptions, a full proof is available: each point has a neighborhood where the function exceeds half its positive value; compactness gives a finite subcover; the minimum of those finitely many positive halves is a positive bound valid everywhere. Those assumptions, not the displayed samples, establish the scope. The present finite method does not invent or infer that compactness premise. It reports the infinite brief as unsupported by this executable input grammar, without a truth verdict.

Thus native falsity, a restriction on observations, incomplete source evidence, an unsupported input language, and an unattractive finite output are different diagnoses. None is relabelled as the method merely running out of ideas on a recognized input.

## 7. Fair comparison and complete accounting

### Direct reasoning on exactly these claims

A has a shorter direct proof. Since \(2\cdot2=1\) modulo 3, take

\[
x=2(a+b),\qquad y=2(a-b)\pmod3.
\]

Then \(x+y=4a=a\) and \(x-y=4b=b\). Adding and subtracting the two native equations forces these values, so the witness is unique. This proof also makes clear why selecting \(x\) before seeing \(b\) can fail.

B has a five-case proof. The input sum \(s=a+b\) belongs to \(\{-2,-1,0,1,2\}\). The corresponding \((c,d)\) values are \((-1,1),(0,-1),(0,0),(0,1),(1,-1)\). Substitution verifies all five cases. If two pairs represent the same sum, \(3(c-c')=d'-d\); the right side lies between −2 and 2, so both sides must be zero. The pair is unique.

These direct proofs introduce the useful algebraic inverse or sum variable explicitly. The generic method does not claim to find those shorter native descriptions. Its established advantage over an injunction to “find the proof device” is that the declared finite design task is actually executed without leaving that choice to a second designer.

### Strong prepared graphical calculus

The strongest relevant comparator under the same finite source access is an exact relational/decision calculus with named-variable equality, join, quantification, case restriction, witness readback, and exact plan optimization. Give it the same primitives and tariff, and it can produce **the same plans and the same minima**. There is no claimed separation from an equally equipped calculus.

This comparison is stronger than giving the baseline a diagram with its decisive translation missing or comparing only against an arbitrary poor variable order. Cost-based choice of joins from nonprocedural predicates is established in System R [S1]. Elimination and conditioning are established general reasoning resources [S2]. Ordered decision diagrams provide another established graphical calculus for finite Boolean reasoning, with explicit variable-order and worst-case-size limits [S3]. The present construction claims neither their invention nor a literature-wide unique “strongest” calculus.

What is supplied here is the missing end-to-end contract: native recognition before mechanism selection; an explicit complete plan search; a fixed local physical realization; native witness recovery; a stated cost objective; and independent application and reader checks. A prepared calculus that supplies this entire contract already solves this bounded version of the design task.

### Separate charges

| Item | A main | B main |
|---|---:|---:|
| Native arithmetic tuple checks | 54 | 81 |
| Positive native tuples supplied | 18 | 9 |
| Evaluated planner states | 300 | 179 |
| Selected charged records | 388 | 223 |
| Fixed full-table fallback records | 530 | 365 |
| Operation cards, excluding terminal cards | 23 | 22 |
| Actual final SVG panels, including native/terminal panels | 33 | 32 |
| Actual table cells, including headers and repeated displays | 672 | 432 |
| Standalone HTML bytes | 244,576 | 178,921 |
| Recovered witness decision entries | 18 | 18 |
| Opponent input pairs independently checked | 9 | 9 |
| Native atom checks on those recovered plays | 18 | 9 |

Teaching requires the native interpretation, typed equality and variable identity, the prefix's observation rule, the finite-table convention, and the selected local rules. The general method has six operation rules plus the terminal convention. A's selected proof uses JOIN and CASE; B's uses CASE. The reader must also learn backwards witness recovery. These are disclosed requirements, not zero-cost perceptual intuitions. No timings or human comprehension advantage were measured.

All seven independent inputs cost 462 arithmetic translation checks when each full file is revalidated separately. Table reuse can reduce incremental work for the dependency variants, but the independent audit did not take that credit. Search explores rejected plans, and their best continuation costs are retained in producer records. The reader artifact omits those alternatives, while retaining every selected mathematical step.

| Native input | Verdict | Selected records | Fallback records | Minimum observation-release cost |
|---|---|---:|---:|---|
| A main | True | 388 | 530 | 0 |
| A-v1: two sums | False | 192 | 486 | No repair in this class |
| A-v2: x before b | False | 227 | 474 | 1 |
| B main | True | 223 | 365 | 0 |
| B-v1: no negative carry | False | 79 | 300 | No repair in this class |
| B-v2: c before b | False | 116 | 309 | 1 |
| B-v3: carry must be zero | False | 107 | 419 | No repair in this class |

## 8. Prospective protocol, reader review, and the correction

The procedure was frozen before the independent author supplied the native claims. The author knew the procedure but did not receive a preferred proof device for the examples. The author is not claimed to have been historically blind to this research topic.

The engine and initial generic renderer were frozen before their authors or the second operator opened the independent native files. The sealed package has separate native inputs, reader questions, and expected-answer audit files. The second operator ran exactly:

```sh
python3 q182_run.py withheld/native demonstrations
```

There was no per-example proof-device argument or code patch. The operator produced all seven results, then froze the selected reader artifacts. Only then were the ten reader challenges released to a fresh agent with no inherited producer history. That reviewer received the native meanings, conventions, and selected figures, without producer search alternatives or expected answers.

The reviewer recovered fresh witnesses, assessed every changed premise and tempting inference, and found a real presentation defect: initial SVG paths indexed retained branches, whereas the reader JSON IDs indexed values in the full domain. The mathematical branches were correct and each SVG sequence was internally navigable, but cross-format references could disagree.

That defect is resolved in the final `final/` artifacts. The generic renderer now uses the canonical JSON node IDs for every visible panel and CASE continuation, and checks their semantic branch paths. The initial code and artifacts are preserved; the complete correction and a new hash manifest are recorded in `Q182-05-reference-correction.md` and `Q182-05-reference-correction-freeze.json`. All nine final reader JSON files are byte-identical to their original frozen proofs. No native table, selected plan, cost, or strategy changed. The correction is disclosed as post-review work rather than misreported as part of the initial blind construction.

The reader also requested explicit proof/refutation polarity in the CASE legend and direct continuation navigation. The final HTML supplies all four polarity rules, states the established verdict, and links every nonterminal card to its correct continuation. These changes add conventions and navigation without changing any proof JSON or corrected SVG. Their record is `Q182-05-reader-usability-correction.md`. The independent reader's full answers and subsequent limited reviews are in `Q182-05-reader-review.md`. This is an agent technical review, not a human comprehension experiment.

## 9. Verification and use

The generic engine audit checks **5,202 finite native games**, **11,220 recovered opponent plays**, and **177,239 total planner-state evaluations**. It exhausts all Boolean single relations through three variables under every prefix, all pairs of two-coordinate relations under every two-variable prefix, and all overlapping binary-relation pairs under every three-variable prefix. Typed, nullary, empty-conjunction, unused-variable, invalid-input, and maximum-bound cases are included. Every primitive is selected in a generic case. The largest tested single input evaluated 6,350 states, below the proved 9,308 bound. These counts are implementation evidence; the completeness proof covers the rest of the declared range.

The corrected renderer's generic audit checks 140 selected/fallback certificates, 617 cards, and 8,485 actual SVG table cells. It rejects eight targeted mutations, including missing required branches, incorrect joins, changed quantifier dependencies, typed-value collapse, altered leaves, and incorrect node references. The finalizer verifies the original frozen proof hashes, local relation operations, complete table geometry, and every visible reference for all nine final readers.

After reader review, the separately sealed native audit was released. It agrees with every verdict and minimum repair, independently checks all 462 atomic candidate tuples and 540 complete native assignments, and verifies 60 explicit author strategies/counterstrategies. A separate check verifies all 60 compiler-decoded plays and all 42 plays of the reader's five counterstrategies; different valid counterstrategies are allowed. All ten reader answers agree with the native evidence. All 15 sealed files retain their original hashes.

The independent final presentation review found D1, D2, and D3 resolved: all 185 proof-panel references agree with their JSON IDs, all 166 CASE links preserve the branch values, and all 379 HTML fragment links resolve. No remaining mathematical or convention defect was identified within the review scope. A fresh-directory reproduction reproduced 212 initial reader files, 16 producer certificate records, and 221 final reader artifacts byte for byte. Absolute paths in the operator log and optional PNG encoding are excluded from that byte-reproduction claim. The runnable release check and detailed results are `q182_verify.py` and `Q182-05-verification.json`.

The production engine, checker, SVG/HTML renderer, and reproduction commands use Python's standard library. The optional PNG helper uses Sharp when available; complete SVG/HTML proofs remain usable without it.

From the extracted package directory:

```sh
python3 q182_synthesis.py --self-test
python3 q182_render_v3_checks.py
python3 q182_run.py withheld/native reproduced-initial
python3 q182_finalize_v3.py --out reproduced-final
python3 q182_verify.py --reproduce
```

For a new recognized input:

```sh
python3 q182_synthesis.py --compile input.json --output compiled.json --reader reader.json --repair
python3 q182_render_v3.py reader.json --out figure
```

The input schema and every output field are specified in `Q182-05-output-schema.md`. The two filenames in the last command are user-selected input/output arguments, not incomplete program bodies; the supplied implementations are complete.

## 10. Closure of the requested obligations

| Obligation in Q182-request-05 | Resolution |
|---|---|
| State reach before choosing the technique | Finite native syntax and bounds; recognition independent of truth/device |
| Preserve quantifiers, dependencies, boundary cases, and witnesses | Prefix semantics, source-support invariant, dual readback, explicit empty/nullary cases |
| Deliver the design decision | Exact recurrence chooses compatible joins, products, fibres, or cases and their fixed visible realization |
| Same step on independently specified different needs | A's common-pair compatibility plus partition and B's partition alone selected by the identical recurrence |
| Give a reader the figure without the producer's derivation | Separate reader HTML/SVG/JSON; fresh reviewer excluded from search/audit files |
| Fresh consequence, changed hypothesis, tempting false inference | Ten released reader challenges, five false variants, native witnesses/counterstrategies |
| Diagnose unavailable warrant and construct a feasible repair | Explicit indistinguishable observation histories; minimum one-pair releases and final repaired figures |
| Universal coverage beyond demonstration instances | Soundness, termination, complete fallback, exact finite optimization, and constructive readback theorem |
| Charge translation, search, hints, teaching, and recovery | Explicit tuple/state/record/panel/readback counts and access/freeze protocol |
| Compare direct reasoning and a strong prepared calculus | Full short direct proofs; equality with an equally equipped exact relational/decision calculus acknowledged |
| Decide what the general goal has achieved | Complete bounded design procedure; stated mathematical and reader limits, without a claim of arbitrary invention |

The remaining limits are part of the proved contract: finite fully specified native evidence, linear observation order, fixed inference/figure grammar, a declared record objective, and a reader able to inspect the finite tables and references. An infinite theorem, an unprovided native translation, a novel primitive inference, or empirical readability requires additional assumptions or evidence. None is silently counted as solved by these finite figures.

## Sources and evidence

- **[S1]** P. Griffiths Selinger et al., *Access Path Selection in a Relational Database Management System* (1979). [Original paper](https://web.eecs.umich.edu/~michjc/eecs584/Papers/selinger_1979.pdf); [IBM publication record](https://research.ibm.com/publications/access-path-selection-in-a-relational-database-management-system). Used only for the established cost-based query-planning comparison.
- **[S2]** Rina Dechter, *Bucket elimination: A unifying framework for reasoning*, Artificial Intelligence 113 (1999), 41–85. [Author-hosted paper](https://ics.uci.edu/~dechter/publications/r76A.pdf). Used only for the established elimination/conditioning comparison.
- **[S3]** Randal E. Bryant, *Graph-Based Algorithms for Boolean Function Manipulation* (1986). [Author-hosted paper](https://www.cs.cmu.edu/~bryant/pubdir/ieeetc86.pdf). Used only for the decision-diagram comparison and its stated limits.
- **Formal derivation:** `Q182-05-procedure.md`, `Q182-05-discovery-theorem.md`.
- **Executable evidence:** `q182_synthesis.py`, `q182_render_v3.py`, `q182_render_v3_checks.py`, `q182_finalize_v3.py`, `generic-checks.json`, and `final/final-reader-audit.json`.
- **Independent evidence:** `Q182-05-second-operator.md`, `Q182-05-comparison-audit.md`, `Q182-05-reader-review.md`, and the sealed native/challenge/audit files after their documented release.
- **Prior question context:** the supplied round-03 and round-04 resolution packages and Q148 links remain in the copied `Q182-request-05.md`. This report supplies an executable design-selection step in place of another manually chosen native theorem mechanism.
