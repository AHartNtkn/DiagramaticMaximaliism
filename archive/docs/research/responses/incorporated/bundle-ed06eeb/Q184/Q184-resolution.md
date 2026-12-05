# Q184 resolved: discover a consequential observation together with its drawing

## Result and scope

**Yes, with an explicit mathematical prior, an interest principle, and a reader model.** This submission supplies a complete procedure, a newly authored specimen whose intended interpretation was withheld, an actual drawing, a native checker, exact comparisons, and interventions. It does not require a question, selected subset, proposed property, coordinates, or reading convention in the input.

The implemented native family is a finite permission relation and the law “choose once per row, with no column reuse.” The procedure searches arrangements and counting readings together. Its completeness claim is exact within its stated finite grammar. A separate theorem shows that its elementary counting rule can explain **every unusable permitted pair in every feasible finite relation**, without the implementation's size or drawing-budget bounds. The drawing budget can prevent all such explanations from appearing together.

The positive claim concerns this procedure and specimen. It is not a claim that the procedure invents a useful question about every mathematical subject, that this familiar counting argument is a new theorem, or that people spontaneously notice the offered observation.

## 1. Figure and reading instructions — before the consequence

The source supplies two finite sets of opaque identifiers, a binary permission table, and one law. A completion chooses one permitted column for each row, and no two rows choose the same column.

Read the figure using these instructions:

1. Each row and column label denotes the corresponding native identifier.
2. A dot means that row may choose that column. An empty cell means it may not.
3. A completion chooses one dot in each row and never uses a column twice.
4. At each pair of heavy lines, count the row and column prefixes and inspect the rectangles they delimit. Gray diagonal regions only help align the bands.
5. Determine what restrictions follow for completions. Identify exact pairs and justify the restriction from the visible evidence.

![The procedure's unannotated reader figure](reader.png)

The figure preserves every native row, column, and permitted pair. Neither dot color nor a hidden answer field marks an unusable pair. The procedure chose the ordering and boundaries. Before continuing, a reader can record a prediction in `Q184-reader.html`; its answer section is initially closed. The static figure is also supplied as `reader.svg` and `reader.png`.

### Consequence revealed

Put

\[
\begin{aligned}
S_1&=\{\texttt{mhaufa},\texttt{xavzyv},\texttt{8hxzs2}\},\\
T_1&=\{\texttt{fg5qgj},\texttt{3fp7wb},\texttt{7kvhjr}\},\\
S_2&=S_1\cup\{\texttt{tjmm52}\},\\
T_2&=T_1\cup\{\texttt{836fwa}\}.
\end{aligned}
\]

The three rows of (S_1) have no dots outside the three columns of (T_1). Their three distinct choices therefore exhaust (T_1). Every row below the first horizontal line must avoid those columns. Similarly, the first four rows exhaust the first four columns: the upper-right rectangle at the second boundary is empty.

These two visible relations rule out exactly seven individually permitted choices:

| Row | Column |
| --- | --- |
| `see3z6` | `3fp7wb` |
| `4nrak4` | `fg5qgj` |
| `4nrak4` | `836fwa` |
| `udv6y2` | `836fwa` |
| `tjmm52` | `fg5qgj` |
| `tjmm52` | `7kvhjr` |
| `t2juq9` | `7kvhjr` |

The first boundary excludes five pairs; the second excludes five; their intersection has three pairs. The union has seven. This is the frozen procedure's first returned observation. Direct enumeration of every native injective assignment independently verifies that these are **all** the permitted pairs absent from every completion. See `evidence/first-result.json`, `checker.py`, and `evidence/independent-main-check.json`.

Two further consequences follow from that discovered arrangement:

* **A forced choice:** `tjmm52` must choose `836fwa`. Its other two dots lie in already exhausted columns. Every native row and column has degree at least two, so no degree-one entry supplied this answer.
* **Independent construction choices:** solve the (3\times3) diagonal relation, use the middle forced pair, and solve the (4\times4) diagonal relation. Every combination of those local choices gives a completion, and every completion arises uniquely this way.

In the displayed top-row order, the three possible top assignments are

| `mhaufa` | `xavzyv` | `8hxzs2` |
| --- | --- | --- |
| `fg5qgj` | `3fp7wb` | `7kvhjr` |
| `3fp7wb` | `fg5qgj` | `7kvhjr` |
| `7kvhjr` | `3fp7wb` | `fg5qgj` |

The five possible bottom assignments are

| `see3z6` | `4nrak4` | `udv6y2` | `t2juq9` |
| --- | --- | --- | --- |
| `gjke2m` | `y6hk8f` | `5wejxc` | `wzz5vh` |
| `gjke2m` | `wzz5vh` | `5wejxc` | `y6hk8f` |
| `5wejxc` | `gjke2m` | `y6hk8f` | `wzz5vh` |
| `5wejxc` | `y6hk8f` | `gjke2m` | `wzz5vh` |
| `5wejxc` | `wzz5vh` | `gjke2m` | `y6hk8f` |

Restriction to the three diagonal bands and union of local functions are inverse maps. Thus the completion set is in bijection with a product of cardinalities (3,1,5), and has exactly (15) members. This is a bijection claim, not an inference from equal counts. `audit_main.py` constructs the product and checks equality with the complete native solution set.

The forced choice and factorization are supplementary deductions, not fields secretly supplied to the initial discovery engine. The first returned observation was the two-prefix, seven-pair exclusion.

## 2. Why this observation is worth offering

The declared principle is: **offer a short checked relation that settles many separate construction decisions, or exposes why an entire proposed construction is impossible.** This is a reason for offering the observation, not a claim about an individual's preferences.

Here the native table has 25 permitted pairs. Its undirected incidence graph is connected; all row and column degrees are at least two. Yet seven permissions cannot participate in any completion, one remaining permission is forced, and completion choices factor into three disjoint row–column bands. The drawing exposes a distinction between *permission in the native table* and *membership in some complete construction*. That distinction changes what to attempt: seven apparent choices can be discarded, one choice can be fixed, and two smaller assignment problems can be solved independently. The independent enumeration verifies all of these assertions.

The graphic's relevant relations are exact: row/column alignment, empty prefix rectangles, equality of two finite cardinalities, and the positions of the remaining dots. The evidence is not an attached theorem label. A reader can reconstruct the reason using the marks. Adding two answer-bearing colors would not replace the empty-rectangle evidence.

The interest principle is specialized. Someone interested only in total permission count may decline the offer. No claim is made that excluded-pair coverage measures all mathematical interest.

## 3. Native input, priors, and implemented procedure

### Native data

Let (X,Y) be finite sets and (R\subseteq X\times Y). A completion is an injective function

\[
f:X\longrightarrow Y,\qquad (x,f(x))\in R\text{ for every }x\in X.
\]

The executable accepts 1–10 rows and 1–10 columns. Its exact JSON schema is illustrated by `native.json`: a schema identifier, opaque row identifiers, opaque column identifiers, a 0/1 table, and the native law. Identifiers may coincide across the two sorts; they must be distinct within each sort. Extra input fields are rejected.

The internal prior is disclosed. The designer supplies finite-injection counting, a grammar of incidence grids with paired boundaries, the interest principle above, and the ability to inspect labels and rectangles. Those are not inferred from the table. The exact observation, useful subsets, geometric arrangement, and interpretation of this specimen were not supplied.

### Generate an arrangement and derive its consequence

For each nonempty row set (S), compute

\[
N(S)=\{y\in Y:\exists x\in S\;(x,y)\in R\}.
\]

The candidate arrangement places (S) first among rows and (N(S)) first among columns. Its upper-right rectangle is empty by construction, which the certificate checks separately against the cached native table. The reading compares the prefix cardinalities.

* If (|S|>|N(S)|), a completion is impossible. The procedure returns maximum-deficiency witnesses, breaking those ties by smaller row-set size. All remaining tied witnesses are retained.
* If (|S|=|N(S)|), the reading derives the exclusion relation
  \[
  E(S)=R\cap((X\setminus S)\times N(S)).
  \]
* Otherwise this reading yields no exclusion.

For feasible inputs, also enumerate all strictly increasing chains of proper nonempty equal-cardinality prefixes,

\[
C=(S_1\subsetneq\cdots\subsetneq S_k),\qquad k\leq b\leq3.
\]

Order rows by (S_1,S_2\setminus S_1,\ldots,X\setminus S_k), and columns by the corresponding successive neighbor differences. This is one drawing with (k) paired boundaries. Its consequence is

\[
E(C)=\bigcup_{S\in C}E(S).
\]

Optimize ((|E(C)|,-k)) lexicographically. Thus the procedure first maximizes explained exclusions within the allowed drawing, then minimizes boundaries. It retains every distinct tied exclusion set. Several drawings with the same consequence may be reduced to one certificate; record order affects that presentation choice, not which distinct native consequences survive.

The declared default reader allows at most three paired boundaries. A zero-boundary reader receives “no offer in this grammar.” An unproductive relation similarly receives no invented positive observation. No universal interestingness conclusion follows from either response.

### What is jointly selected

A candidate is a chain of geometric prefixes together with its counting reading and native consequence. Whether several implications can be presented together depends on their nesting and the boundary budget. A set of individually valuable facts is not automatically one admissible figure.

The implemented abstraction factors efficiently through subsets rather than enumerating every row permutation. This is exact for the grammar: any prefix order defines a subset chain; every subset chain induces the displayed order above; orders within a band change none of the stated readings or their costs. A title or property name is not used to select a fixture-specific branch.

This is a bounded co-design procedure, not an unrestricted search through every possible mathematical formula or visual medium. Section 6 states precisely when staging the same search is equivalent.

## 4. Proofs and guarantees

### 4.1 Counting soundness

For every completion (f), the restriction (f|_S) injects (S) into (N(S)). If the target set is smaller, no such (f) exists. If the finite sets have equal cardinality, (f(S)=N(S)). Injectivity then prohibits every row outside (S) from choosing a column of (N(S)). This proves every reported exclusion. Unions of the consequences from several valid boundaries remain valid. ∎

For drawing soundness, it is enough to inspect an empty rectangle (S\times(Y\setminus T)) and count (|S|=|T|): the same proof uses (f(S)\subseteq T). The engine additionally verifies the stronger equality (T=N(S)).

### 4.2 A shortage exists whenever completion is impossible

Choose an injective permitted partial assignment of maximum size. If it does not assign every row, start at an unassigned row (r_0). Traverse a permitted row–column pair, then traverse from an assigned column to its assigned row, repeating as needed. If an unassigned column is reached, reverse choices along a simple alternating path from (r_0); this extends the partial assignment, contrary to maximality.

Let (S) be the reached rows. All columns of (N(S)) are assigned, and their assigned rows are reached. Every reached row other than (r_0) was reached as the assigned row of such a column. Thus the matching gives a bijection

\[
N(S)\longleftrightarrow S\setminus\{r_0\},
\]

so (|N(S)|=|S|-1). Conversely, a shortage prohibits a completion by §4.1. Therefore exhaustive subset search correctly distinguishes infeasible sources from feasible ones. ∎

### 4.3 Every unusable permitted pair in a feasible source has a counting witness

Assume a completion (f) exists. Then a permitted pair ((x,y)) belongs to no completion **if and only if** there is (S\subseteq X\setminus\{x\}) such that

\[
y\in N(S),\qquad |S|=|N(S)|.
\]

Sufficiency is §4.1. For necessity, suppose ((x,y)) is unusable. If (y\notin f(X)), changing only (f(x)) to (y) would use it, so (y=f(r_0)) for a row (r_0\ne x).

On rows define (r\to s\) exactly when (R(r,f(s))). Also allow an exit from (r) to any permitted column outside (f(X)). If a simple path (r_0,r_1,\ldots,r_k=x) exists, assign (x) to (f(r_0)), and each (r_i) for (i<k) to (f(r_{i+1})). This is a completion using ((x,y)). If a path instead reaches an exit to an unused column (z), assign (x) to (f(r_0)), shift choices along that path, and assign its last row to (z). The path can avoid (x), since reaching (x) already gives the first construction. Both cases contradict unusability.

Let (S) be all rows reachable from (r_0). Consequently (x\notin S), no neighbor of (S) is unused by (f), and the assigned row of every neighbor is also reached. Hence (N(S)\subseteq f(S)). The reverse inclusion holds because (f) is a completion. Therefore (N(S)=f(S)), proving the required equality and membership of (y). ∎

This theorem supplies a mathematical reason for the grammar: its individual readings collectively explain exactly the forbidden permitted choices. It does **not** imply that three nested boundaries always explain them all.

### 4.4 Exact optimality in the graphical grammar

There are finitely many nonempty subsets and finitely many strict chains of length at most (b\leq3). All native predicates and the ranking terminate. Every admissible chain is visited; every reported chain is certified; the ranking retains exactly the highest-coverage consequences with the fewest boundaries. Therefore the procedure terminates, is sound, and is complete for that objective in the declared grammar. ∎

This is not a Pareto claim over every recorded cost coordinate. In particular, equal-coverage one-boundary offers may have different literal recovery costs. Those costs are reported, but they are not an extra tie-breaker in the frozen policy.

The unoptimized search is exponential. Neighborhood computation uses (2^{|X|}-1) subset steps after reading the native matrix. The number of length-(k) chains is at most the number of assignments of rows to (k+1) ordered bands, ((k+1)^{|X|}). The implementation checks possible successors directly and reports those tests. No polynomial-time or global aesthetic-optimality claim is made.

## 5. Withheld trial and independent checks

A separate software agent authored one (8\times8) relation, without reading the method or sibling work. The only schema guidance was the finite relation and injective-choice law. It deliberately constructed a nontrivial specimen, generated opaque identifiers, shuffled row/column order, and kept the interpretation, useful partition, counts, checker, and mutations undisclosed. It was not a uniform random sample.

Before opening the native table, the main procedure, renderer, typed-SVG reader, checker, and specification were frozen. The first run was recorded before the author explanation was requested. No replacement specimen was requested. The native SHA-256 is

`380b29d68f3e48c373a5335b0e867d1359b220ba164164bad34890a6ea268cb6`.

`evidence/freeze.json`, `evidence/first-run.json`, and `author/post-reveal-check.json` record the sequence. The author independently confirmed that the seven returned pairs exactly match the pre-disclosure native enumeration. The author-selected groups were of sizes (3,1,4); the procedure found the two useful prefixes without receiving those groups.

This is procedural separation between software agents with access to one filesystem. It is not cryptographic blinding, a human trial, or evidence of general performance on independently sampled research problems.

The independent checker was written before its author read the discovery engine or main table. It enumerates all (8!=40{,}320) injective assignments and checks their native permissions, then independently recomputes the optimum. It confirms 15 completions, 18 usable permitted pairs, seven unusable permitted pairs, and the unique two-boundary optimum.

Additional implementation evidence is finite and precisely scoped:

| Check | Result |
| --- | --- |
| Every binary relation with each side of size 1–3 | 682 relations |
| Engine vs independent native checker at budgets 0–3 | 2,728 comparisons passed |
| Typed-SVG reading on the small cases that return figures | 591 readings passed |
| Separate complete small audit | 311 feasible, 371 infeasible; tight witnesses match all 382 unusable permitted pairs among feasible cases |
| Input row/column order changes on the main case | 48 comparisons preserve all selected native consequences |
| Checker corruption tests | Seven incorrect certificates rejected |

These checks are reproducible by `tests.py`, `audit_small.py`, `experiments.py`, and `checker.py --self-test`. They support the implementation; the proofs above establish the arbitrary-finite mathematical statements.

### What the reader evidence does and does not show

`figure_reader.py` reads the trusted SVG writer's primitive-type tags, coordinates, and visible text. It does not read the native JSON, engine output, or a hidden answer. It reconstructs the exact seven pairs. Its scope is a typed-SVG interpreter, not optical perception or validation of arbitrary CSS-edited SVG.

A separate software agent received only the PNG and reading instructions before seeing the answer. It recovered the counting argument, forced choice, and seven dot positions. It misread `4nrak4` as `4hrak4`, affecting two written pair names. The original response is preserved, alongside a separate correction audit. This is evidence of structural recovery in that one agent reading, with a transcription failure; it is not evidence of spontaneous human noticing or perfect raster reading.

### Post-freeze corrections

The original first ledger counted 255 cardinality comparisons but omitted 254 subsequent equality tests. The corrected count is 509. Drawing accounting was also extended to include diagonal shading, background, and title/footer marks; shortage reading counts were corrected to stop when the contradiction is established. The selection rule, chosen prefixes, native exclusions, layout, and first figure did not change. Original sources and first output remain in `frozen/` and `evidence/first-result.json`; the amendment record and replay check make these corrections inspectable.

## 6. Comparison under equal information and declared resources

All methods receive the same native relation, native law, interest principle, cached source access, and reader bound. None receives the hidden partition as free advice.

### Exact staged search suffices

Let (F) be the finite native consequences generated by the grammar. For each (f\in F), let (D_b(f)) be its admissible drawings under reader bound (b). Write (W(f,d)) for the declared score, with forbidden drawings excluded, and retain every tie. Then

\[
\max_{f\in F,\;d\in D_b(f)}W(f,d)
=\max_f\left(\max_{d\in D_b(f)}W(f,d)\right).
\]

An empty inner maximum has a formal bottom score. If every envelope is bottom, including the zero-boundary case here, return “no offer” rather than selecting an infeasible drawing.

A staged method that retains every consequence until its graphical envelope is known is exactly equivalent to joint search. A first stage can also rank by that exact envelope. Either way, the lookahead is charged. `experiments.py` implements consequence grouping followed by this envelope calculation and verifies equality with the joint result at all four reader budgets.

A genuinely native-only ranking is sufficient if feasibility is (F\times D) and (W(f,d)=A(f)+B(d)), or more generally if every fact has the same optimal graphical adjustment. Then maximizing (A) first preserves the optimum. This is a precise condition, not an assertion that staging is intrinsically weaker.

### What changes when depiction is considered

On this source the actual results are:

| Allowed paired boundaries | Best explained exclusions | Different best consequences | Required boundaries |
| ---: | ---: | ---: | ---: |
| 0 | No offer in this grammar | 0 | 0 |
| 1 | 5 | 2 | 1 |
| 2 | 7 | 1 | 2 |
| 3 | 7 | 1 | 2 |

Thus the figure constraint changes the content offered, not just the appearance of a predetermined seven-pair statement. With one boundary, the seven-pair consequence has no admitted depiction. The procedure returns two smaller alternatives instead.

A specified premature policy ranks native consequences by coverage, commits to the seven-pair consequence, and only afterward applies the known one-boundary constraint. That commitment fails. Both procedures are given the constraint; the premature policy defers using it. This is a limitation of that policy, not an information handicap imposed on the baseline or a separation from all staged algorithms.

### Question nomination

A scripted baseline asks “Does a complete construction exist?” The answer is yes, with a directly checked completion. On this specimen its permutation-order search tries 752 candidate injections and makes 1,581 cached adjacency tests before the first completion. Those exact counts are regenerated in `evidence/experiments.json`; the initial 64-cell source read is charged separately. This answers a legitimate question, but that question does not ask which permitted choices can never be completed.

No experiment here measures how a person would invent a useful question. A person might nominate a better one. Giving the baseline the discovered prefix for free would supply the central insight externally. In the implemented scripted comparator, generating a question naming that prefix is charged the candidate search; another heuristic or nomination method could have a different cost. The attainable clarification in §8 comes after the alternatives are displayed and does not require inventing the hidden observation.

### Ordinary symbolic exploration

Symbolic exploration can derive exactly the same subset equalities and write the same counting proof. An unrestricted symbolic program can simulate this procedure, store its drawing as data, and simulate its specified reader with the same native queries. Therefore this submission claims **no general native-inspection advantage over unrestricted symbolic reasoning**.

Direct enumeration is also a valid symbolic comparator: 40,320 candidate injections and 59,787 cached adjacency tests independently establish the complete support relation. That is the checker used here; it is not asserted to be the best symbolic algorithm. The symbolic subset method can use the same 64-cell read and 255 neighborhood steps as the discovery engine.

The drawing's established role is to supply an inspectable, reconstructible reason and a concrete reading activity, with its admissibility affecting which consequences are offered. Human speed, preference, and unaided discovery are not measured.

## 7. Accounting for every workflow stage

The ledger is a vector of explicitly named events, not an arbitrary conversion of different operations into seconds. These are macro-operation counts, not every interpreter instruction. The reproduction driver additionally times complete phases, including schema checks, list/index operations, serialization and output construction. Those measured timings are environment-dependent; they are not a model of human time. All discovery and validation work remains charged, rather than treating the prepared drawing or a selected question as free.

| Stage | Charged work |
| --- | --- |
| Native ingestion | 64 native cell reads; the complete table is cached |
| Generate neighbor sets | 255 subset-neighborhood steps |
| Classify shortages and equal prefixes | 509 cardinality comparisons |
| Certify candidate empty regions | 31 cached zero-cell tests |
| Compute individual exclusion sets | 31 cached cross-cell tests |
| Candidate drawings at budget 3 | Three chain extensions, eight inclusion tests, three unions, three coverage counts, three ranking comparisons |
| Native inference checks | Two applications of the cut inference rule |
| Prepare the selected grid | 64 cached matrix-cell tests, 25 dots, 16 native identifier labels (96 characters), 18 grid lines, four heavy boundary lines, three shaded rectangles, one background rectangle, four title/footer text elements |
| Teach the reading | Five legend sentences, 79 words, 484 characters; human learning time is unmeasured |
| Parse the typed SVG | 73 XML elements; a complete displayed-incidence index is retained |
| Literal recovery protocol | 14 prefix-label reads, 31 empty-rectangle cell reads, 31 cross-rectangle cell reads: 76 mark reads; two size comparisons and two inference applications |
| Independent native validation | 40,320 candidate injections and 59,787 cached adjacency tests, plus an independent subset/chain optimum check |

The five named cell-inspection phases contribute (64+64+31+31+59{,}787=59{,}977) tests/reads. This is a subtotal, not an exhaustive Python-operation count: input validation and the independent optimum check also inspect data. The complete phase timings include that work. The other recorded units remain separate. Drawing parse operations and specified reader mark reads are separately charged; neither is silently free. The independent checker is a delivered validation cost, not a necessary subroutine of every future discovery run.

The literal reading revisits overlap: there are 19 distinct zero cells and 19 distinct cross-region cells among those 62 cell inspections. If a reader has an exact empty-rectangle primitive, the emptiness part can instead use two aggregate queries. That primitive is an additional assumption, not a claim that a person perceives any rectangle at unit cost. The supplied strict protocol does not need it.

The abstract reader needs two counters and a cursor, plus its written output, with the drawing externally available for inspection. The Python SVG reader additionally stores the entire parsed grid. These are different memory claims and are reported separately.

An exact staged implementation can reuse the same candidate data. The supplied independent staged comparator instead recomputes its neighborhoods, so equal outputs do not imply equal measured implementation time. It is implemented for the feasible main case; the general envelope theorem also applies to shortage offers. A symbolic presentation omits graphical preparation and its visual legend, while still charging its own notation and recovery. Since no tariff between visual reading and symbolic reading was measured, the report does not rank their human costs.

## 8. Ambiguity and attainable clarification

Under one-boundary resources, the stated score leaves two distinct best offers:

| Offer | Common three exclusions | Two additional exclusions | Literal mark reads |
| --- | --- | --- | ---: |
| Three-row prefix | `see3z6→3fp7wb`, `4nrak4→fg5qgj`, `t2juq9→7kvhjr` | `tjmm52→fg5qgj`, `tjmm52→7kvhjr` | 36 |
| Four-row prefix | The same three | `4nrak4→836fwa`, `udv6y2→836fwa` | 40 |

They have different native payoffs. The first directly eliminates the alternatives to the forced middle choice. The second rules out using `836fwa` at two later rows. Equal coverage and one boundary do not select between these payoffs. The implementation returns both. It does not mistake file order or opaque spelling for a mathematical preference.

An attainable question is: **“Which row are you allocating next: `tjmm52` or `4nrak4`?”** After the choices are visible, the answer supplies one bit of relevant preference. Add the explicit rule “among tied offers, maximize decisions settled for the nominated row.” The first answer uniquely selects the three-row prefix; the second uniquely selects the four-row prefix. `experiments.py` checks these selections. Alternatively, choosing minimum literal reading count would select the first; that is a different, clearly stated interest refinement.

A separate symmetric control consists of two identical three-row chains. There are four best one-boundary consequences, each excluding two pairs. A clarification naming proposed choices in both chains selects one. The block-exchange symmetry fixes two of the optima, so this example is **not** used to claim that an invariant singleton optimum is impossible. Its narrower and sufficient conclusion is that the declared score leaves four materially different offers tied.

## 9. Interventions that change the rationale

Each native intervention changes exactly one table entry. The method is rerun without changing its selection rule.

| Intervention | Native check | New offer or implication |
| --- | --- | --- |
| Add `8hxzs2→836fwa` | 30 completions; no forced pair | The first three rows now have four neighboring columns. The old three-row exhaustion argument fails. `tjmm52→fg5qgj` and `tjmm52→7kvhjr` become usable. One remaining boundary explains five exclusions. |
| Delete `tjmm52→836fwa` | Zero completions | The selected offer changes to a shortage: four rows have only three neighboring columns. The suggested action is to repair permissions or capacity before attempting completion. |
| Delete `4nrak4→fg5qgj` | Exactly the same 15 completions, assignment for assignment | A redundant native permission is removed. There are six unusable permitted pairs left; the construction problem's completion set is unchanged. |
| Permit unlimited column reuse | Every permitted pair extends to a total choice | The injection argument no longer applies. For each previously excluded pair, the evidence gives an explicit total choice using it. |
| Restrict the reader to one boundary | Two five-pair offers | The full seven-pair explanation cannot be read using this grammar's one-boundary protocol. |
| Restrict the reader to zero boundaries | No offer from the grammar | This is a resource-relative result, not absence of mathematical facts. |

For the reuse intervention, every row has a neighbor. To extend any permitted pair ((x,y)), select (y) at (x) and any neighbor at each other row. Distinctness is no longer required. This proves the complete disappearance of the original exclusion rationale, not merely failure of one algorithm.

The three native mutations were also independently authored and checked before disclosure. The delivered control files reproduce those changes from the discovered native evidence; they are not substitute main specimens. Native equality is tested by equality of the full completion sets where claimed.

## 10. The disclosed eight-state diagnostic

`diagnostic.py` generates the two opaque transition-table inputs and analyzes them from their tables. The bit descriptions appear only in the separate checking key. It confirms:

* In both sources each move has four cycles of length two, and the generated moves reach all eight states.
* In the independent-toggle source, all three unordered move pairs commute at all eight starts: 24 checks.
* In the modified source, the first/second and first/third pairs commute at all eight starts; the second/third pair fails at all eight starts. Thus 16 of the 24 checks commute.
* At opaque all-clear state `s47`, executing `v` then `w` ends at `s06`; executing `w` then `v` in the modified source ends at `s38`.

`figures/diagnostic.svg` gives actual path diagrams with the move labels and endpoints. Reading the endpoints makes the exchange or its failure visible. This control validates the disclosed contrast; it is not offered as the main discovery. The main specimen uses a different native family, different inference, and no cubes.

## 11. Relation to the cited project work

The cited [purpose-encounters engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/tools/engines/purpose_encounters/README.md) supplies interest in minimum-call constructions and lost tree-record inspections. The [action-views engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/tools/engines/action_views/README.md) supplies fixed derived views; its selection interface receives a chosen subset, history, start, or output. [Q108](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/archive/docs/research/addressed/Q108.md) selects media under declared tasks and reader assumptions.

Here no useful subset or question is supplied. The procedure chooses prefixes, a graphical arrangement, and an exclusion observation from native permissions and laws. Its own counting and graphical prior remains explicit. The difference is tested by the withheld specimen, the reader-budget change, the independent native checks, and the staged-equivalence comparison. Exact retrieved source files and Git blob identifiers are in `context/`; the earlier projects' reported test counts were not rerun or used as evidence for this submission.

## 12. Reproduction and disposition

From the extracted `q184` directory run:

```sh
python3 reproduce.py
```

The core discovery, native checks, SVG generation, and controls use only the Python standard library. PNG regeneration additionally uses Matplotlib; the supplied PNG is already complete. The first result is replayed with the preserved frozen engine. The current engine's native consequence and layout are checked to match that result despite the accounting amendments.

Important outputs are the reading-first HTML, this resolution, the native input, the independently checkable result JSON, exact figures, complete executable sources, native and resource controls, recorded reader response, source provenance, and amendment/freeze records. There is no unfinished implementation or user-supplied missing proof step.

| Request obligation | Disposition |
| --- | --- |
| Native subject without supplied question/insight/depiction | Implemented; exact schema and withheld input preserved |
| Explicit interest and reader assumptions | Defined in §§2–3 and frozen before inspection |
| Actual drawing with reading before consequence | §1 and initially closed HTML reveal |
| Independently checkable native consequence | Exhaustive checker plus general soundness proofs |
| Undisclosed main case distinct from the diagnostic | One independent 8×8 relation; no replacement |
| Joint choice or precise staged sufficiency | Both resource-dependent change and exact envelope theorem |
| Equal-access comparisons and full cost accounting | §§6–7; no free question or preprocessing |
| Changed object/law/reader resource | All three tested in §9 |
| Ambiguity through different native consequences | Two main offers and four symmetric-control offers |
| Attainable clarification | Explicit target-row preference resolves the main tie |
| Access versus spontaneous noticing | Formal protocol, typed-SVG check, and agent transcription limit distinguished |

All requested demonstrations are supplied within the stated scope. General human salience and unrestricted discovery outside this grammar are not conclusions of the experiment.
