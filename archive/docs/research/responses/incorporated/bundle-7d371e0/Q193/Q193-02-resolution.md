# Q193-request-02 — Complete formal resolution

## Result and scope

The construction below supplies an unmarked figure, a reader with explicitly limited prior knowledge, an executed location procedure, a separate native interpretation procedure, and a new construction and prediction. The subject is assigning distinct eligible workers to jobs. The reader derives an impossibility result from individually meaningful eligibility facts; it is never initially supplied a rule saying that a blank rectangle proves impossibility.

The exact geometric gain is a change from **one uniformly blank rectangular certificate to a minimum of sixteen uniformly blank rectangles describing the same certificate**. Reordering preserves the native relation and unrestricted ability to solve the assignment problem. The result does not assert a reduction in total image acquisition, a lower bound on arbitrary selections, or human spontaneous discovery.

All numerical results in this report are reproducible with `python q193_02.py --output generated`. The complete implementation is [q193_02.py](q193_02.py); its recorded inputs, measurements, native witnesses, controls, and exhaustive checks are in [Q193-02-verification.json](generated/Q193-02-verification.json). Mathematical claims have proofs below. The [interactive gallery](generated/Q193-02-gallery.html) separates a location response, an interpretation response, and a subsequently revealed construction task. It is an exploration and recording interface, not a completed human experiment.

## 1. Start with the native brief

There are exactly eight jobs and eight workers:

\[
J=\{A,B,C,D,E,F,G,H\},\qquad W=\{1,2,3,4,5,6,7,8\}.
\]

Eligibility is a finite relation \(E\subseteq J\times W\). The designer receives these literal native records, before choosing a display:

| Job | Eligible workers |
|---|---|
| A | 1, 2, 3, 4, 5, 6, 7, 8 |
| B | 2, 5, 7 |
| C | 1, 2, 3, 4, 5, 6, 7, 8 |
| D | 2, 5, 7 |
| E | 1, 2, 3, 4, 5, 6, 7, 8 |
| F | 2, 5, 7 |
| G | 1, 2, 3, 4, 5, 6, 7, 8 |
| H | 2, 5, 7 |

These are 44 eligible pairs, stored separately from any layout in [Q193-02-native.json](generated/Q193-02-native.json). There is no field naming a deficient subset, selected rectangle, feasibility answer, or repair.

The reader's native task is to find a function

\[
f:J\longrightarrow W
\]

such that \((j,f(j))\in E\) for every job and \(f(j)\ne f(k)\) whenever \(j\ne k\). If no such function exists, the reader should justify that conclusion. This task supplies the distinctness constraint; geometry does not determine whether worker reuse is permitted.

The intended formal reader already knows ordinary names, finite sets, equality, enumeration of finite functions, and elementary reasoning about completions of a partial relation. It can read an ordinary labelled grid. It does not know Hall's theorem, a blank-rectangle feasibility rule, the layout algorithm, the special job subset, or the source relation through a second channel.

The prior permits arbitrary eligibility relations on these fixed sets. In particular, the reader is **not promised** that the job neighborhoods are comparable by inclusion or that some rows are identical. Such a promise would add correlations between unread facts and change the later certificate lower bound.

## 2. A working method for a second designer

### Applicability, stated before choosing a witness

For a finite assignment brief with \(|J|=|W|=n\ge1\), define

\[
N(j)=\{w\in W:(j,w)\in E\}.
\]

Use the following arrangement when every two neighborhoods are comparable by inclusion. This is a condition on native eligibility facts, not on a hoped-for visual effect. The supplied raster implementation demonstrates single-character names on the eight-by-eight instance; the mathematical method below applies to arbitrary finite \(n\).

1. Compute every \(N(j)\).
2. Sort all jobs by increasing \(|N(j)|\), breaking ties by native name.
3. Check that each neighborhood in the resulting order is a subset of the next. Reject this applicability claim if a check fails.
4. For each worker, find the first row in which that worker is eligible. Use an index after the last row for a worker never eligible.
5. Sort workers by that first index, breaking ties by native name.
6. Draw the complete incidence grid. Use one uniform dot for every eligible pair and an unmarked cell for every other pair. Print the native axis names. Do not highlight a region.

This algorithm neither solves the assignment problem nor compares a prefix's number of jobs with its available workers. It does not search for a failed subset and then arrange only that subset. It orders every row and column from the native inclusion relation. The designer supplies the grid convention, typography, tie-breaking order, and homogeneous-region measurement facility.

For the stated source, the resulting row order is

\[
B,D,F,H,A,C,E,G,
\]

and the column order is

\[
2,5,7,1,3,4,6,8.
\]

### Why this native condition is useful

Write the sorted neighborhoods as

\[
N(j_1)\subseteq\cdots\subseteq N(j_n),\qquad d_i=|N(j_i)|.
\]

If worker \(w\) first becomes eligible in row \(p(w)\), then

\[
w\in N(j_i)\quad\Longleftrightarrow\quad p(w)\le i.
\]

Consequently, every row's marked cells are an initial segment in the chosen column order. Its blank cells are the remaining suffix.

For this native class, a distinct assignment exists exactly when

\[
d_i\ge i\quad\text{for every }i=1,\ldots,n.
\]

Necessity: the first \(i\) jobs have no eligible workers outside \(N(j_i)\); an injection for them needs \(i\) distinct members of that set. Sufficiency: process jobs in order. At step \(i\), at most \(i-1\) workers have been used, while at least \(i\) workers are eligible for \(j_i\). At least one eligible worker remains; choosing it preserves the induction.

When \(d_i<i\), the first \(i\) rows and the last \(n-d_i\) columns form a blank rectangle whose negative eligibility facts alone exclude an assignment. Extending it to an inclusion-maximal blank rectangle preserves those facts. Thus inspecting **all** maximal blank rectangles is complete for detecting impossibility in this native class. The theorem and its cardinality rule are for the designer and analyst. They are not supplied to the initial reader.

The proof also fixes an implementation error one might otherwise make: selecting only the largest blank rectangle is not complete. Section 10 supplies a counterexample and the correction.

## 3. The actual initial figure and exact information boundary

![Initial eligibility figure; no region is highlighted.](generated/Q193-02-arranged.png)

The literal native instruction is:

> There are jobs A through H and workers 1 through 8. Assign one eligible worker to each job. A worker may be used at most once. Rows name jobs; columns name workers. A dot asserts eligibility. All eligible pairs are shown.

These names denote exhaustive native sets. The figure supplies the 44 positive incidences and, through completeness, the remaining 20 negative incidences. It supplies no annotation identifying a failed assignment, special subset, selected site, interpretation theorem, or new construction.

The exact formal packet, including the material specification and action repertoire, is [Q193-02-initial-information.txt](generated/Q193-02-initial-information.txt). The later construction/count question appears only in the separate [administrator protocol](generated/Q193-02-reader-protocol.md), withheld initially. The initial packet's additional information is as follows.

**Materials and measurement.** The input is a lossless PNG with three eight-bit RGB channels, an unrotated uniformly spaced square grid, line pigment `(151,168,186)`, and dot pigment `(23,105,128)`. An ideal dot has 177 samples of that pigment. Visible axis symbols use DejaVu Sans Mono at 22 pixels from the ordinary alphabet A–Z and 0–9. Row labels lie in the strip 5–40 pixels left of the grid; column labels lie in the strip 5–40 pixels above it. These are public graphic-material conventions. The grid origin, row permutation, and column permutation must be measured.

**General visual operation.** A navigator can enumerate the inclusion-maximal blank axis-aligned rectangles of any binary grid and order them by decreasing area, then coordinates. This is an explicitly supplied, domain-neutral proposal procedure. It is not a claim about untrained human attention. It applies to arbitrary binary arrays without receiving job names or assignment constraints, and returns positions without native conclusions.

**General native operation.** The reader can enumerate finite functions compatible with literal constraints and test equality of their values. It can ask whether every completion of selected facts satisfies a proposed conclusion. No primitive answers whether a picture is an impossibility witness. The general finite search must perform and charge the work.

**Withheld information.** There is no source-specific dictionary mapping sites to names, no renderer from native eligibility to pixels available to the reader, no selected witness, no initial repair task, and no rule comparing a rectangle's height and width with the number of workers. Ordinary character recognition is calibrated over all 36 glyphs; it is not calibrated over the eight native rows or their eventual positions.

This solution uses the brief's allowance for ordinary visual conventions. Atomic cell meanings are grounded explicitly. The consequential interpretation of a multi-row geometric relation is what remains to be inferred.

## 4. The executed reader: location before interpretation

### 4.1 Acquire the figure and read the visible names

`read_raster` accepts only the PNG path and the initial unordered job and worker name sets. It does not accept the source relation, sorted arrays, native answer, designer procedure, or repair.

It reads all 518,400 RGB pixels. It counts grid-colored samples along every row and column. Positions attaining the maximal counts identify the nine horizontal and nine vertical grid lines; the reader checks their number and uniform spacing. It reads each visible axis glyph in the stated adjacent strip, normalizes the thresholded glyph to its tight bounding rectangle, and compares it with the ordinary alphabet calibration. It rejects missing, ambiguous, or unexpected names. It counts dot-colored pixels in all 64 cell interiors, accepting only zero or 177 in the ideal format.

The observer assumes the stated material format. It is not an OCR claim for photographs, resized images, arbitrary fonts, damaged dots, or adversarial marks. The dot check validates the pigment count, not every possible distorted shape with the same count. Such material ambiguity is excluded by the ideal-input assumption rather than silently resolved by a native oracle.

All native row and column names used afterward were read from visible pixels. The private source relation is used only later as an external correctness check of that reading.

### 4.2 Locate candidate evidence

The geometry procedure builds a 64-cell prefix-sum array and visits every nonempty row interval and every nonempty column interval. There are

\[
\binom92^2=1296
\]

candidate rectangles. It tests whether each is blank. A blank rectangle is inclusion-maximal exactly when no one-cell extension at any of its four sides remains blank; any larger blank rectangle would permit at least one such extension. It returns all maximal rectangles, ordered by area and then coordinates.

On the actual PNG, this finds 150 blank subrectangles and exactly one maximal blank rectangle. Its half-open grid indices are

\[
[0,4)\times[3,8).
\]

The measured labels translate those indices into

\[
S=\{B,D,F,H\},\qquad T=\{1,3,4,6,8\}.
\]

The geometric procedure has now located a homogeneous relation worth checking without receiving these indices, names, dimensions, or a location cue. It has not yet concluded anything about assignment feasibility. Generic candidate production and consequential interpretation are separate functions in the implementation.

### 4.3 Infer its native consequence without a rectangle rule

The ordinary cell convention and completeness sentence establish the twenty native facts

\[
(j,w)\notin E\qquad(j\in S,\ w\in T).
\]

To ask what this selected evidence warrants, permit **every other** pair. The affected jobs may then use any worker in

\[
C=W\setminus T=\{2,5,7\}.
\]

The native checker enumerates all functions \(S\to C\), comparing their worker values for equality. It does not branch on a height/width inequality or a Hall predicate. There are \(3^4=81\) candidate functions; the executed loop rejects all 81, using 207 pairwise worker-equality tests before the first collision in each candidate. Therefore even this permissive completion has no distinct assignment for the four named jobs. No completion satisfying the selected negative facts can have a full assignment.

The compact explanation **four named jobs can use only three named workers** describes the result of that search. It was not an input rule. The formal reader has produced the native meaning of this measured relation on this instance; no claim is made that it has autonomously synthesized a general mathematical theory or learned a new cognitive strategy.

## 5. Why the interpretation is warranted

The distinction between a suggestive region and a justified conclusion can be made exact. Let selected observations establish positive facts \(F^+\) and negative facts \(F^-\), with the fixed exhaustive sets \(J,W\). Define

\[
\mathcal V(F^+,F^-)=
\{E:F^+\subseteq E\subseteq(J\times W)\setminus F^-\}.
\]

Set \(E_{\min}=F^+\) and \(E_{\max}=(J\times W)\setminus F^-\).

**Impossibility criterion.** The selected evidence forces impossibility exactly when \(E_{\max}\) has no injective assignment. If the largest allowed relation has none, its subrelations have none. Conversely, \(E_{\max}\) is itself an admissible relation, so an assignment there refutes the claim that the selected evidence forces impossibility.

**Positive-witness criterion.** A particular assignment valid in every admissible relation exists exactly when \(E_{\min}\) has an injective assignment. An assignment using only affirmed pairs works in every completion; conversely it must work in \(E_{\min}\), which is one of those completions.

If neither condition holds, the selected evidence is inconclusive. A matching in \(E_{\max}\) must not be misreported as a matching in the actual source. It is a counterexample to a proposed local impossibility inference. Positive source certification requires checking the positive eligibility facts of the proposed assignment.

For a blank rectangle, \(F^+=\varnothing\) and \(F^-=S\times T\). The code's enumeration on affected jobs is equivalent to testing \(E_{\max}\): unaffected jobs have every worker available, so an injection on the affected jobs extends to the remaining jobs because the two total native sets have equal size.

These hypothetical completions define **what the selected certificate proves**. The observer has already acquired the entire raster, and can translate all its cells. We do not erase those acquired facts or pretend that the observer is globally uncertain about the source after the scan. Deliberately weakening the evidence tests the sufficiency of a local justification.

More generally, if an observation transcript is compatible with interpretations \(\Omega_o\), and \(A(\omega)\) is the set of acceptable native outputs under interpretation \(\omega\), a specific output is warranted only if it belongs to

\[
\bigcap_{\omega\in\Omega_o}A(\omega).
\]

The quantifiers are \(\exists a\,\forall\omega\), not merely \(\forall\omega\,\exists a\). Two native interpretations with identical allowed observations and disjoint acceptable answers cannot be distinguished by a zero-error reader. An induction over an adaptive transcript proves this for deterministic readers; coupling the same random seed in both runs proves the corresponding randomized obstruction. Section 8 gives a concrete competing pair and the needed extra instruction.

## 6. A consequence that was never displayed

Only after location and interpretation are recorded, ask:

> Add as few eligibility pairs as possible to permit a full assignment. Give the additions and an assignment. Then predict how many full assignments are possible after your chosen change.

The initial figure shows neither a changed pair, an assignment, nor an assignment count.

### Executed fresh-task procedure

The formal reader reconstructs the native relation from its measured cells. It checks that the consumed impossibility certificate's negative pairs are absent from that relation. The certificate proves that zero additions cannot work. More generally, a change set disjoint from all its negative facts cannot remove that contradiction.

The reader now enumerates addition sets in increasing cardinality, skipping any that preserve every negative fact of the certificate. For each remaining set, it enumerates all complete worker permutations, tests eligibility, records valid assignments, and counts them. This is generic finite search using the stated prior skills. No special repair formula, partition rule, or expected count is installed in this reader.

The first one-pair candidate is \(B\to1\). Checking all \(8!=40,320\) worker permutations, with 136,800 eligibility-membership tests including early rejection, finds 144 valid assignments. The first is:

| Job | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Worker | 3 | 1 | 4 | 2 | 6 | 5 | 8 | 7 |

All eight workers are distinct. Every selected pair except \(B\to1\) was visibly eligible. The earlier impossibility proof supplies the lower bound of one addition; this assignment supplies the upper bound. Therefore the minimum is exactly one.

### Explicit explanation of the new count

After adding only \(B\to1\), every complete assignment must use that added pair. If it did not, all four jobs in \(S\) would still be restricted to \(C\), which the discovered certificate ruled out.

The three remaining jobs \(D,F,H\) must then use \(2,5,7\) bijectively. The four unrestricted jobs \(A,C,E,G\) must use \(3,4,6,8\) bijectively. Every such choice is eligible, so the number is exactly

\[
3!\,4!=144.
\]

The separate `factorized_consequence` routine checks the 25 original positive facts supporting the two Cartesian products—nine for the first group and sixteen for the second—and enumerates these 144 constructions. It agrees with the generic reader. This routine executes the explicit analyst derivation above; it is not evidence that a previously unspecified factorization heuristic was spontaneously acquired.

The same proof works for each of the twenty possible additions \((s,t)\in S\times T\): assign \(s\) to \(t\), biject the other three jobs in \(S\) to \(C\), and biject the other four jobs to \(T\setminus\{t\}\). Thus any one of these additions permits a complete assignment and yields 144 of them. The receipt records an assignment after each individual addition, while the chosen repair's exact count is checked by full permutation enumeration.

## 7. Reorganization with data, guidance, task, and resources fixed

![The same eligibility relation in ordinary job and worker order.](generated/Q193-02-reordered.png)

The control uses rows A through H and columns 1 through 8. It preserves the same 44 labelled positive pairs, 20 negative pairs, task, completeness instruction, text, colors, glyph sizes, dot count, grid pitch, and 720-by-720 RGB canvas. Only row and column placement changes. The same reader operations and budgets are available; each view is actually decoded from its own PNG.

### Location result

The control has 24 blank subrectangles and sixteen inclusion-maximal blank rectangles: four have area two, and twelve have area one. The geometric procedure still succeeds at locating every maximal blank region. What disappears is a single homogeneous rectangle naming all twenty relevant negative facts.

### Interpretation result

Every individual control rectangle excludes at most two workers for one job. The native checker finds a consistent maximal completion after its first one-job candidate in each of the sixteen cases. Every local result is `region_inconclusive`.

Combining the negative facts from all sixteen regions recovers exactly \(S\times T\). The same native search then rejects 81 functions with 207 equality tests, just as in the arranged view. Applying the generic native solver to the full measured relation also gives the same answer in either view. Native interpretation and the new repair remain available.

### The exact one-versus-sixteen theorem

First, all twenty negative facts are indispensable for a negative-fact certificate of impossibility under the stated unrestricted native prior. Take any one pair \((s,t)\in S\times T\). If that single prohibition is not established, consider the completion that makes it eligible and leaves every other original eligibility fact unchanged. Assign \(s\) to \(t\), the three other jobs in \(S\) bijectively to \(C\), and the other four jobs bijectively to \(T\setminus\{t\}\). This is a full assignment consistent with every other negative fact and all original positive facts. Therefore any proper subset of the twenty negative facts fails to force impossibility.

Second, in the arranged view those twenty cells are precisely one blank rectangle, so the minimum cover by uniformly blank rectangles is one.

Third, in the reordered view the rows B, D, F, H are separated by fully marked rows. A blank rectangle cannot cross an intervening fully marked row, so its height is one. In any of the four restricted rows, the forbidden column positions have four separate contiguous runs:

\[
\{1\},\quad\{3,4\},\quad\{6\},\quad\{8\}.
\]

A blank column interval cannot bridge two runs because an eligible cell separates them. Every one of these runs has an indispensable negative fact. Hence at least \(4\cdot4=16\) blank rectangles are required. The sixteen maximal blank rectangles attain this bound.

This is a lower bound on **decomposition into uniformly blank rectangles**. It is not a lower bound on arbitrary image acquisitions, arbitrary rectangular selections, symbolic set descriptions, or total solution time. One can select the entire mixed matrix once, parse all its cells, and recover the same twenty facts. The implemented observer already acquires every pixel in both cases. Likewise, the symbolic statement \(S\times T\) is concise in either ordering once the sets have been identified.

The organization therefore changes an available local proof: one maximal homogeneous-region proposal already warrants the native conclusion in the arranged view; no individual proposal warrants it in the control. It changes neither the logical content of the full labelled table nor the ability of an unrestricted symbolic calculation to solve the task. This is the precise contribution claimed for geometry.

## 8. The smallest justified additional grounding

Remove only the sentence **“All eligible pairs are shown.”** Keep the dot assertion, native names, task, and pixels.

Two native interpretations now agree on everything displayed:

1. The displayed positives are the complete eligibility relation. The four restricted jobs have only workers 2, 5, 7, so no distinct assignment exists.
2. The displayed positives are a partial positive report. In addition, H is eligible for worker 1, but that pair was not reported. Then A–3, B–2, C–4, D–5, E–6, F–7, G–8, H–1 is valid.

No pixel measurement can distinguish these interpretations: their displayed positives and geometry are identical. The ambiguity concerns what absence asserts. It is not resolved by improved image recognition or a more exhaustive spatial search.

The five-word completeness instruction removes the second interpretation. Relative to these two reporting protocols, one binary distinction is necessary and sufficient. This is a minimality claim about that specified ambiguity family, not about the shortest possible English sentence or every possible prior knowledge state. It leaves the multi-job impossibility inference to the reader's native reasoning.

Exhaustive worker names are also necessary. If an undisplayed worker could be available, the displayed negative facts would not establish the same domain restriction. The initial packet therefore explicitly fixes the complete native sets.

## 9. Fresh native transfer and task changes

### A native case that defeats a duplicate-row shortcut

After the first interpretation, give three new jobs P, Q, R and workers 1, 2, 3, with

\[
N(P)=\{1\},\qquad N(Q)=N(R)=\{1,2\}.
\]

No new figure or worked example is supplied. Ask whether a distinct assignment exists and require named evidence.

All three jobs are restricted to workers 1 and 2. The same restriction-and-distinctness reasoning rejects the assignment. This conclusion cannot be obtained merely by looking for an oversized class of equal neighborhoods: the singleton class \(\{P\}\) has one eligible worker, and the class \(\{Q,R\}\) has two. Neither equal-neighborhood class is individually deficient.

The actual eligibility lists allow four candidate functions; the native checker rejects all four. If using only the three facts excluding worker 3, their maximal completion allows eight functions, all rejected. These are distinct evidence contracts and distinct search counts. The code checks both. This is formal transfer of the same native inference procedure, not a report about a person's learning.

### Permit worker reuse

Keep the original relation and figure, but remove the distinctness requirement. Now the function assigning worker 2 to every job is valid. Each of its eight positive pairs is checked in the receipt.

The blank rectangle still states twenty true ineligibilities. It no longer implies failure of the changed task. A fully marked worker column directly supplies a solution; collective restrictions on four distinct representatives are no longer the relevant issue. This changes the appropriate design emphasis and confirms that the native task, as well as the measured geometry, determines the consequence.

### Incomplete reports

If the reporting task supplies only observed eligible pairs, leave blanks explicitly unknown or supply an additional mark for confirmed ineligibility. Do not reuse the original blank-cell inference. A complete-report instruction is appropriate only when the source really is exhaustive. The two native interpretations in Section 8 explain this design decision without a speculative perceptual claim.

## 10. Failure cases and their complete remedies

### Largest area is not a native decision rule

Take eight inclusion-ordered neighborhoods with sizes

\[
(1,1,4,4,8,8,8,8),
\]

where each neighborhood is the indicated initial segment of workers 1 through 8. The largest blank rectangle has dimensions four by four and area 16. Its selected facts let four jobs use four workers, so it is inconclusive. A different maximal blank rectangle has dimensions two by seven and area 14. Its facts restrict two jobs to worker 1 and prove impossibility.

The corrected protocol enumerates **all** inclusion-maximal blank rectangles. It interprets the area-16 proposal as inconclusive and the area-14 proposal as impossible. The companion [figure](generated/Q193-02-area-counterexample.png) and the recorded logical-matrix replay exhibit both results. This prevents the geometric selector from serving as an undeclared native-answer oracle.

### Four available workers for four jobs is inconclusive locally

For neighborhood sizes \((4,4,4,4,8,8,8,8)\), the maximal blank rectangle also has dimensions four by four. There are \(4^4=256\) possible functions on its four selected jobs, including \(4!=24\) injections. The executed checker stops at the first injection, its 28th function after 57 equality tests, and correctly returns inconclusive.

To see why this local result is not a positive certificate, let the selected jobs be \(U\), the remaining candidate workers be \(D=\{1,2,3,4\}\), and the excluded workers be \(T=\{5,6,7,8\}\). Both native relations below agree on the selected blank region \(U\times T\):

\[
E_{\mathrm{good}}=(U\times D)\cup((J\setminus U)\times T),
\]

\[
E_{\mathrm{bad}}=(U\times D)\cup((J\setminus U)\times\{1,2,3\}).
\]

The first permits a complete assignment by two bijections. In the second, all eight jobs are restricted to four workers, so no complete assignment exists. The selected negative region alone distinguishes neither. For the actual balanced source, a separate native search returns and checks a complete assignment.

### Incomparable neighborhoods invalidate the arrangement guarantee

Consider five jobs and five workers with

\[
N(A)=N(C)=N(E)=\{1,2\},\quad N(B)=\{3,4\},\quad N(D)=\{4,5\}.
\]

All degrees are two. Degree-and-name ordering keeps A, B, C, D, E; first-entry worker ordering keeps 1, 2, 3, 4, 5. Every single job has two neighbors. Each contiguous two-job interval has at least four; the three-job intervals have respectively four, five, and four; both four-job intervals have five; the full interval has five. Thus no contiguous row interval has fewer available workers than jobs. No single blank rectangle in this ordering can force impossibility. The program verifies that every maximal-rectangle interpretation is inconclusive.

Nevertheless, the noncontiguous subset \(\{A,C,E\}\) has only workers \(\{1,2\}\), so the source is impossible. The native solver confirms this. The inclusion check rejects the chain-based arrangement's applicability before it is advertised as complete.

A second designer must either use the supplied exact native solver or explicitly pay for an additional grouping/search method. This example does not prove that no arrangement could work: placing A, C, E together would help. It proves that the stated uniform ordering has no such guarantee outside its stated native class.

Even for a source that the designer knows is inclusion-ordered, the reader was not given that promise. It must not infer feasibility merely because individual proposed regions are inconclusive. A positive answer is certified by an actual assignment whose native pairs are checked.

## 11. A strong symbolic baseline and the complete cost categories

The baseline receives the same exhaustive job and worker sets, native task, eligibility relation, and opportunities for preparation. It can use adjacency lists, sets, sorting, equality checks, exact assignment search, and the designer's computed order. It is not restricted to reading an inconvenient string or to mentally simulating pixels.

For this instance, a sorted adjacency list can put B, D, F, H next to their three eligible workers, and it can explicitly describe the same negative relation \(S\times T\). An explanatory sentence saying that four jobs are restricted to three workers would teach the decisive consequence. Such an explanation is a legitimate alternative, but its information belongs in the teaching/output budget; it cannot simultaneously be treated as information withheld from the reader.

The supplied native backtracking baseline orders jobs by neighborhood size, then searches eligible workers. It refutes the source in 16 recursive calls and 48 worker-choice tests, after native preparation. Its generic minimum-repair search tests two addition sets—zero changes, then B–1—and returns the same minimum and assignment using 25 recursive calls and 76 worker-choice tests in total. These are search counters, not total machine-instruction counts. Computing neighborhoods adds 64 relation-membership probes; ordering and set operations also cost work.

The diagram is not shown to beat that baseline in total work. The defensible gain is the available one-region homogeneous certificate and the valid route from an unfamiliar arrangement to a native consequence without a supplied rectangle interpretation.

### Named measurements from the executed main views

| Work category | Arranged view | Reordered view |
|---|---:|---:|
| Acquired RGB pixels | 518,400 | 518,400 |
| Grid-pigment pixel tests | 518,400 | 518,400 |
| Axis glyph crop samples | 30,800 | 30,800 |
| Axis threshold tests, both glyph passes | 33,584 | 33,584 |
| Glyph-calibration pixels prepared | 82,944 | 82,944 |
| Glyph-calibration threshold tests, both passes | 89,345 | 89,345 |
| Cell-interior dot-pigment tests | 193,600 | 193,600 |
| Logical prefix-sum cells | 64 | 64 |
| Candidate rectangles | 1,296 | 1,296 |
| Range-sum queries, including maximality checks | 1,465 | 1,374 |
| Maximal blank proposals | 1 | 16 |
| Maps tried for separate proposals | 81 | 16 |
| Worker-equality tests for separate proposals | 207 | 0 |
| Additional maps after combining control facts | 0 | 81 |
| Additional equality tests after combining control facts | 0 | 207 |

Pixel acquisition, comparisons, crop copying, and template construction are distinct activities; the table does not add them as if they were identical time units. Glyph calibration is actually repeated for each `read_raster` call and is charged in both columns. The code uses exact integer channel values and coordinates. Prefix sums are integers between zero and 64 in the main figures; no real-number precision or unbounded visual discrimination is assumed.

### Work outside those counters

**Preparation and production.** The arranged source uses 64 relation-membership probes to construct neighborhoods, seven adjacent subset tests, another 28 membership probes to compute first-entry worker indices, and two sorts of eight names. For general \(n\), these operations take \(O(n^2+n\log n)\) time with the displayed incidence and finite-set operations charged. Each main view initializes a 518,400-pixel RGB canvas, tests all 64 native pairs, draws 18 grid lines, 44 dots and 23 text items, and serializes PNG and SVG outputs. Font rasterization, pixel writes, serialization, and compression remain production work; drawing-call counts are not claims of constant-cost image production.

**Teaching.** The entire initial packet is given verbatim, including the complete-report sentence, literal cell convention, native distinctness constraint, general rectangle policy, and calibrated material grammar. No time-to-learn claim is made. The general 36-glyph calibration costs recorded in the table are additional to any prior human literacy, which is simply part of the declared formal reader model.

**Measurement and geometry.** Grid maxima and spacing reductions scan the row/column count arrays; glyph recognition also performs bounding-coordinate reductions and pattern lookup. Prefix construction is \(O(n^2)\); enumeration of all rectangular windows and their bounded side-extension tests is \(O(n^4)\). Sorting the maximal proposals costs additional comparisons. Full RGB acquisition, conversion, crop copying, and the measured color tests are charged at their actual raster scale, rather than silently replaced by a 64-item logical read.

**Interpretation.** The main certificate is rechecked against 20 cached cells and emits 20 negative pairs. Building its four native domains performs 32 exclusion-membership tests. Enumerating maps on \(h\) affected jobs with at most \(c\) available workers costs up to \(c^h\) candidate tuples and \(\binom h2\) equality comparisons per tuple, plus domain construction, tuple generation, and evidence-set operations. A surviving partial injection is extended in the maximal completion and checked. The main 81/207 counters give the actual search work, not a substitute for these other operations.

**New consequence.** The generic reader examines one addition set after consuming the impossibility proof, then all 40,320 complete permutations and 136,800 eligibility-membership tests. The analyst's factorization check additionally reads 25 positive facts and constructs and checks 144 eight-job assignments. The independent baseline minimum-repair calculation, twenty single-edge necessity witnesses, ambiguity checks, and general-family verification are additional validation work. None are treated as free reader capabilities.

No numerical human speedup, one-glance claim, or sixteenfold runtime advantage follows from these measurements. The two visual organizations have equal physical resources but different homogeneous certificate decompositions.

## 12. Verification, reproducibility, and closure

The replay verifies both main figures from their exported PNGs, including native name decoding. It compares the measured relation with the independent literal source only as a test oracle. It records the observed rectangle coordinates, decoded names, native proof, repair, returned assignment, and new count.

The additional mathematical implementation checks cover every nondecreasing degree profile for sizes one through five. Their number is

\[
\sum_{n=1}^{5}\binom{2n}{n}=2+6+20+70+252=350.
\]

For each profile, independent enumeration of complete worker permutations agrees both with the existence criterion \(d_i\ge i\) and with whether interpreting all maximal blank rectangles yields an impossibility certificate. These are logical-matrix checks, not 350 optical or PNG-decoding trials. The balanced and largest-area examples likewise have logical interpretation checks and separately generated figures. The all-size guarantee is the proof in Section 2, not an extrapolation from finite tests.

The native JSON used by this release has SHA-256:

`bad05e8e7f07523383b0f9e9f5f542779ce8494273d221d489faa1701d782c8d`

The source is complete. It generates the figures, the exact initial packet, the gallery, the raw native records, and the verification receipt. The README states dependencies and execution instructions. The gallery uses only local browser JavaScript and embedded SVGs; recorded responses are downloaded only on request. Its optional solution reveals and access to page source mean it is not a secure blinded experimental platform. For a human trial, give one initial PNG and the literal packet, withhold the report and answer reveals, record location and interpretation before revealing the new task, and assign the reordered view to a separate initial session. No such participant observation is claimed here.

| Requirement in the request | Resolution |
|---|---|
| Begin with a precise native subject and reader prior | Sections 1 and 3; literal native JSON and exact packet |
| Withhold answer, witness location, decisive rule, and matching renderer | Separate source, PNG-only observation input, no Hall/dimension predicate in interpretation |
| Give another designer an applicable method | Native inclusion test, uniform order, proof, and exact fallback in Sections 2 and 10 |
| Deliver an actual unmarked figure | Both PNGs and SVGs; first figure in Section 3 |
| Test location without a cue | All 1,296 windows scanned; unique maximal blank region recovered from pixels |
| Test meaning separately | Literal negative facts, maximal-completion semantics, 81-function refutation |
| Require a previously undisplayed native consequence | Minimum repair, named full assignment, and count 144 from generic finite search |
| Keep native labels and witnesses checkable | Decoded axes and all returned assignments in the receipt |
| Reorganize without changing data/guidance/resources | Two equal-canvas views of the same relation; Section 7 |
| State what survives the shuffle | Complete native information, global inference, repair, and count survive |
| Identify the geometric contribution precisely | Exact minimum homogeneous blank-rectangle certificate cover: one versus sixteen |
| Compare a strong symbolic alternative | Native backtracking, minimum-repair baseline, sorted lists, equal preparation opportunities |
| Charge acquisition, production, teaching, search, and checking | Named counters plus all remaining cost categories in Section 11 |
| Identify a subject/task/guidance change | Incomparable neighborhoods, worker reuse, incomplete reports |
| Resolve ambiguity with justified instruction | Indistinguishable complete/partial reports; five-word completeness instruction |
| Avoid unsupported human claims | Formal measurement and inference claim only; no participant results asserted |

There is no outstanding empirical claim hidden in this resolution. The requested formal construction, its failure cases, the corrected protocol, its precise geometric contribution, and the necessary grounding instruction are all supplied and checked.

## References and provenance

The request's two diagnostic examples motivate the separation between locating evidence, interpreting it, and applying the interpretation. This construction uses a different native subject and does not rely on reproducing either diagnostic's renderer or demonstrations. The supplied [translation exercise](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/domain-problems/translation-exercises.md) motivates using a new native task and avoiding a human-learning claim from correctness alone.

For mathematical context, the distinct-representatives criterion is classical: P. Hall, “On Representatives of Subsets,” *Journal of the London Mathematical Society* s1-10 (1935), 26–30, [DOI: 10.1112/jlms/s1-10.37.26](https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/jlms/s1-10.37.26). The paper's Theorem 1 gives the general criterion. The restricted-family proof, the particular native certificates, and the organization/control arguments needed here are given explicitly above; no reader familiarity with that theorem is assumed.

