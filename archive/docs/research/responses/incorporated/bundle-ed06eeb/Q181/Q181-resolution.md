# Q181 — Derive the contacts that perform the reasoning

## Result

There is a constructive answer, with a necessary qualification. Native explanations determine identities, balances, dependencies, and residual inequalities. A reader's permitted operations determine which of those relations can be made cheaper by placement. **Choose the native evidence and its physical realization together.** An exclusion table saying which alternatives each explanation defeats does not, by itself, determine a preferred arrangement.

The construction developed here has one rule:

> Normalize candidate native explanations to signed incidence records. Identify the repeated native names and additive quantities used by their checks. Realize the required identifications as contacts, and the required sums as concatenated lengths. Select evidence and placements jointly, subject to native readback, coverage, physical resolution, and cost.

This produces the assignment figures requested in the question, a fresh branching assignment example, and an independent family of real-inequality figures. The latter requires metric concatenation and endpoint comparison rather than cycle tracing. Both families include a change that preserves the answer but changes the reason, harmless renaming, explicit readback, and an arrangement ablation. A four-term polynomial gives an exact obstruction to letting identical exclusion evidence choose a single preferred one-dimensional arrangement; an additional spatial dimension resolves the obstruction.

The claims are deliberately separated:

1. The native assignment and rational-inequality theorems below are complete for their stated mathematical classes.
2. Bounded joint synthesis is complete relative to its stated physical grammar, proof checker, and bounds.
3. The implemented figure generator computes the displayed constructions and a small exact assignment-layout search. It is **not** an implementation of the entire abstract bounded search, nor a claim of an optimum among all possible pictures.
4. Reader-operation counts are formal costs. No human-comprehension advantage is asserted without a human study.

The executable checks, source inputs, SVG/PNG figures, and a separate reader sheet accompany this report. All claims about the examples are proved below and checked by the supplied code.

## 1. What the designer receives

For assignments, the source consists of finite sets of workers and jobs, a permission relation, a feasible reference bijection, and the question:

> Recover the feasible assignments. Identify fixed workers. For each worker who can change, identify the workers whose changes are forced by that change.

For inequalities, the source consists of a rational matrix and right side, with variables ranging over all real numbers, and the question:

> Is the system feasible? For a negative answer, recover nonnegative multipliers of original inequalities that justify the obstruction.

Neither source supplies cycles, a selected contradictory subsystem, multipliers, coordinates, a visual vocabulary for its mathematical terms, or a renderer. In particular, the existence-only question would be too weak for the assignment brief: displaying one alternative would answer existence while leaving forced dependence unsettled.

### 1.1 Physical and reader resources

Use a finite page with labelled points and directed or undirected segments. Thickening a segment into a rectangle makes its length legible; thickness has no mathematical meaning. Distinguishable labels are opaque names unless the legend gives them a numeric interpretation. The reader can perform the following acts.

| Act | Meaning | Charge |
|---|---|---:|
| Read | Inspect a printed source name or rational number | 1 inspection |
| Match | Compare two native names for equality | 1 equality comparison |
| Follow | Follow one unambiguous segment to its incident labelled point | 1 trace |
| Branch | Inspect the alternatives incident with a point | Charge each inspected segment |
| Compare | Compare endpoints on rails with the same origin and scale | 1 comparison |
| Add | Add two inspected rational values | 1 arithmetic act; bit cost recorded separately if needed |
| Move | Rigidly translate a segment to a specified endpoint or origin | 1 relocation |
| Write | Record one native assignment entry or one row multiplier | 1 output act |

The counts are a declared model, not measurements of a reader's attention. In particular, a global name lookup is not silently free: the stated fallback scans source labels. A reader with an index or additional memory can use a different cost model, which must be priced explicitly.

For metric observations, nonzero segments and the final strict gap must be at least a specified resolution, denoted by epsilon. Rational lengths can be put on an exact lattice by clearing denominators. The required scale and page width are charged. Equality of an arbitrary pair of approximately printed real lengths is not an exact mathematical oracle. In the displayed examples, all lengths are integer multiples of the shown unit, and the strict gap is a full unit.

### 1.2 Costs and the role of the legend

Keep at least four prices: producer work P, physical support S, legend description L, and reader work R. With N intended readings, a scalar tariff can price the total as

\[
P+L+N R,
\]

subject to the page limit on S. A Pareto comparison avoids committing to arbitrary relative weights. Finding a minimum-cost design is producer work; do not insert the time spent proving that minimum into a self-referential optimization objective.

The legend is not free. The assignment legend teaches the reference-job convention and the rule for selecting vertex-disjoint cycles. The inequality legend teaches signed coefficient lengths, addition of nonnegative multiples of inequalities, and the convention that every displayed row has multiplier one. Thus the selected row tags and that convention already expose the multiplier vector. The geometric gain is in checking cancellation and the residual sign, not in pretending that the reader independently discovered the selected multipliers.

The separate reader sheet prints no feasibility verdict, assignment list, or producer trace. It does print the evidence selected for inspection and the conventions needed to interpret it. That distinction is essential: a figure can exhibit evidence without withholding every part of a witness.

## 2. One discovery rule, before the applications

### 2.1 Normalize the native checks

Write a signed incidence record as

\[
(r,t,a),\qquad a\in\mathbb Q,
\]

where r identifies an original premise, permitted move, or equation, and t identifies a native term or balance equation. Keep Boolean restrictions and exact-one restrictions as separate guards. A zero sum by itself need not be a legal assignment.

Clear denominators when a unit-token realization is wanted. A coefficient of magnitude k then yields k distinct unit records, each retaining its original r and t references. A rational-length segment can replace this expansion when the physical precision permits it. Neither expansion nor the resulting page size is free.

Use one task-independent constructor grammar:

- make a point bearing a source-derived name;
- make an oriented segment with labelled endpoints;
- take disjoint unions;
- identify endpoints whose assigned native names are equal;
- concatenate nonnegative segment lengths end to end;
- align origins and compare the resulting endpoints.

There is no cycle, matching, inequality, or bar-chart constructor. Assigning native fields to endpoint identities, choosing which contributions to retain, choosing which sums to concatenate, and choosing coordinates are design decisions to be derived.

Three semantic bridges justify the geometry:

1. Identifying equally named endpoints implements substitution of the same native index.
2. Concatenation implements addition of nonnegative rational magnitudes.
3. With equal origins and scale, coincident endpoints mean equal totals, and endpoint order means order of totals.

The source's own laws must then justify the native conclusion: exact-one assignment laws in one application, addition of inequalities in the other. These laws do not follow merely from attractive geometry.

### 2.2 Joint selection and recognition

For each candidate native derivation, construct its required identifications and sums. Search over its source support, assignments of record fields to geometric roles, allowed endpoint identifications, placements, and readback programs. Retain a candidate only if all the following checks pass.

**Provenance.** Every native name and number is a source datum or a justified derived value. An arbitrary instance identifier, encoded verdict, or uncharged certificate string is not an admissible mark.

**Sound bridges.** Each geometric observation has a native interpretation valid throughout the declared source class, not merely at one accidentally convenient numerical drawing.

**Readback.** The reader constructs a native assignment, row-multiplier obstruction, or other requested justified consequence. Recognizing a shape as meaning “yes” does not pass.

**Coverage.** All requested distinctions are supported. For assignments this includes completeness and conditional dependence; a single alternative is insufficient. For an inequality obstruction, a subset of premises suffices because adding premises cannot invalidate their consequence.

**Physical fit.** The exact placement equations, nonincidence conditions, resolution bounds, and page bounds hold.

**Spatial contribution.** Under the declared readback, a specified arrangement ablation either makes a bridge unavailable or adds a positive cost to reconstructing it.

These are checkable useful-start conditions. They do not assume a preferred finished picture. Sections 3 and 4 give direct native algorithms producing the candidate records. Section 5 proves that minimizing source support before checking geometric fit can select the wrong explanation.

### 2.3 Bounded synthesis theorem

Fix finite grammars for source terms and physical operations, a sound decidable native proof checker, and finite bounds on term-expression length, proof length, rational coefficient bit length, mark count, legend length, and reader-program length. Use a finite coordinate grid and also bound the number of **executed reader acts**, or restrict readbacks to explicitly bounded loops. Require bounded checker-accepted derivations of every uniform semantic bridge and every coverage claim; decidable checking of a proposed proof does not by itself make semantic validity or coverage decidable. Then exhaustive enumeration returns a minimum-cost design admissible under this certificate contract, or establishes that none meets these proof and physical bounds.

**Proof.** There are finitely many derivations, supports, role assignments, label expressions, placements, legends, and reader programs within the bounds. Check each proposed provenance, bridge, readback, and coverage derivation with the specified proof checker. Simulate each concrete readback only up to its act bound; reject an overrun. Check the finite placement and resource conditions directly. Soundness of the checker makes accepted semantic derivations valid. Enumerate, discard failures, and minimize cost over the remaining finite set. An empty set excludes the declared proof and physical bounds; it need not exclude a semantically valid design lacking a proof in that bounded proof grammar. QED.

The no-lookup condition is syntactic: admissible labels belong to the fixed source-term grammar and carry bounded provenance derivations; readers may use only the stated typed bridges, not arbitrary string or integer decoding. There is no general-purpose algorithm here for detecting whether an unrestricted program secretly encodes an answer. The decoder is uniform, its output is a native witness, and its bridges are locally checked. The theorem's substantive application consists of deriving useful record roles and bridges, which the following examples do explicitly. The finite-enumeration theorem alone would not settle Q181.

## 3. Assignment figures derived from exact-one laws

### 3.1 Native derivation of the directed relation

Let M be the given reference bijection. Relabel jobs temporarily by their reference owners: job M(j) has owner index j. For a candidate assignment let x_ij be 1 when worker i receives M(j), and 0 otherwise.

The native restrictions are

\[
x_{ij}\in\{0,1\},\quad
\sum_jx_{ij}=1,\quad
\sum_ix_{ij}=1,
\]

with forbidden pairs fixed to zero. Eliminate each diagonal variable using its worker equation. The equation for reference job M(i) becomes

\[
\sum_{j\ne i}x_{ji}=\sum_{j\ne i}x_{ij},
\qquad
\sum_{j\ne i}x_{ij}\le1.
\]

Thus a permitted nonreference choice i→j has signed balance vector e_j−e_i. Its two endpoint names are forced by the native equations. Identifying equal endpoint names produces a directed relation

\[
i\to j
\iff i\ne j\text{ and worker }i\text{ permits }M(j).
\]

The drawing has one worker point per reference worker/job pair. This is a derived identification through M, not an assertion that a worker and a job are the same native entity. Its inverse interpretation is retained in the legend.

### 3.2 Complete cycle theorem

**Theorem.** Feasible assignments are in bijection with families of pairwise vertex-disjoint directed simple cycles of this relation, including the empty family.

**Proof.** A feasible assignment N makes M inverse composed with N a permutation of the workers. Its nontrivial permutation cycles use permitted nonreference choices and have distinct workers. Conversely, give each worker on a chosen directed cycle the reference job of its successor; keep M elsewhere. Every choice is permitted. Each selected cycle permutes its own reference jobs, and disjoint cycles use disjoint sets of those jobs. Every worker and every job is used exactly once. The permutation-cycle decomposition is unique, so the two constructions are inverse. QED.

For a worker i that can change, define

\[
F(i)=\{j:\text{every feasible assignment changing }i\text{ also changes }j\}.
\]

The definition includes i itself. Report fixed workers separately, avoiding a vacuous “everything is forced” answer for an impossible change. The theorem gives

\[
i\text{ is fixed}\iff\text{no directed cycle visits }i,
\]

\[
F(i)=\bigcap_{C\ni i}V(C)
\quad\text{when }i\text{ is movable}.
\]

For the forward implication in the second equation, the cycle through i in any changed assignment must include every vertex in the intersection. For the converse, if a cycle through i omits j, select just that cycle. It is a native counterexample to the proposed forcing of j.

### 3.3 The required pair, the fresh instance, and renaming

Job numerals in the following table abbreviate reference jobs; worker and job sets remain distinct.

| Panel | Native permitted jobs, in worker order | Every feasible assignment |
|---|---|---|
| A | {1,2}; {2,3}; {1,3} | (1,2,3), (2,3,1) |
| B | {1,2}; {1,2}; {3} | (1,2,3), (2,1,3) |
| C | {1,2}; {2,3}; {1,3,4}; {4,5}; {3,5} | (1,2,3,4,5), (2,3,1,4,5), (1,2,4,5,3) |

![Assignment figures A–D.](assignment_figures.png)

In A, the derived relation is 1→2→3→1. Once any worker takes the next reference job, its former owner must also change, and the propagation returns only after all three changes. Hence F(1)=F(2)=F(3)={1,2,3}.

In B, the only directed cycle is 1→2→1. Worker 3 has no nonreference permission. Thus F(1)=F(2)={1,2}, and worker 3 is fixed. The answer “another assignment exists” stays true; the relation that explains the answer changes from a three-worker obligation to a two-worker exchange and an isolated fixed worker.

C is a fresh object. Its only simple directed cycles are

\[
(1,2,3),\qquad(3,4,5).
\]

They intersect at worker 3 and cannot both be selected. Every point is reachable from every other along directed paths, but the exact forcing sets are

\[
F(1)=F(2)=\{1,2,3\},\quad
F(3)=\{3\},\quad
F(4)=F(5)=\{3,4,5\}.
\]

Changing 3 forces a disjunction: either both 1 and 2 change or both 4 and 5 change. It forces no particular other worker across all feasible assignments. A single strongly connected region would lose this distinction. The two closed tracks meeting at one named point preserve it.

D applies the harmless bijection

\[
(1,2,3,4,5)\mapsto(P,K,R,M,T)
\]

to both worker names and their corresponding reference-job names. The same coordinates, incidence, feasible-cycle choices, and reader costs remain valid. The semantic construction commutes with this renaming. A coordinate tie-break based on input order need not preserve literal pixel coordinates under every reordering; the family of admissible optimum grid layouts and its cost are invariant, and the displayed D transports the chosen C layout directly.

### 3.4 What was selected, omitted, and introduced

The generator introduces the reference-owner index and the derived signed move records. It omits the n diagonal arrows, since the native reference convention already supplies them. It identifies each worker with the geometric point for its reference-job owner index, saving a second copy of the job points. It retains **every** nonreference permission. Omitting an arbitrary extra permission could create a spurious claim of forced dependence.

For each connected set in the small figures, the implementation enumerates placements on a 3×3 integer grid, disallowing crossings between unrelated edges and disallowing an edge through an unrelated point. Among legal placements it minimizes the sum of squared directed endpoint distances, then grid bounding area, then a centering and ordering tie-break. Reciprocal arrows count twice in the distance sum; this objective is not the length of their rendered curved strokes. The search examines 15,696 candidate placements across A, B, and C; D reuses the transported C placement. The optima refer to these per-connected-set grid embeddings. Subsequent rigid rotation and separation preserve incidence and endpoint distances but do not optimize final page area or preserve the original axis-aligned bounding-area tie-break. No general cognitive optimum is claimed.

A directly recognizable sufficient subclass has at most one nonreference incoming and outgoing edge at each point. Its nontrivial feasible changes are exactly its directed cycles. A broader successful subclass has a list of consistently directed cycles that accounts for **every nonreference edge**, whose pairwise intersections have at most one worker, and whose cycle/articulation incidence graph is a forest. A simple cycle cannot pass into another listed cycle and return without repeating an articulation worker. Thus this edge-covering list is exhaustive. C passes this criterion. General finite relations still have the cycle theorem, but exhaustive cycle inspection and an uncrossed small-grid placement need not be cheap or possible.

Do not replace all cycles by globally inclusion-minimal changed supports. For example, a relation can have cycle supports {1,2} and {1,2,3}. The global minimum-support list retains only {1,2}, incorrectly suggesting that worker 3 is fixed. The supplied checker includes this regression. Minimization must respect the particular queried worker or preserve all required contrasts.

### 3.5 Readback with the answer hidden

The reader performs the following acts using only the figure, legend, and native question.

1. Follow each directed cycle, revisiting a junction to inspect each untried choice.
2. Write the native assignment obtained by giving each cycle member the reference job of its successor.
3. Combine cycles only when their worker sets are disjoint; keep reference jobs elsewhere.
4. Check that every possible nonreference continuation was considered. Here nonbranching arrows and the two choices at 3 make completeness explicit.
5. For each movable worker, intersect the worker lists of its cycles. A cycle omitting a proposed forced worker is a native counterexample to that proposal.

The cycle theorem is reusable legend knowledge, proved above. It does not state any instance's cycles, feasible-assignment list, or forcing sets. The drawing performs the source/target joins; the reader supplies the general inference from exact-one laws.

### 3.6 Arrangement ablation

![The same permissions assembled and separated.](contact_ablation.png)

V and VI preserve all worker names and all labelled nonreference permissions. VI separates the segment endpoints from their named junctions. A reader must now match the target name of one permission to the source name of the next. Spatial position alone no longer supplies that join.

For a figure whose nonreference permissions are exactly the k records of one cycle, consider one fixed continuation procedure: use the local incident continuation if present; otherwise scan the printed permission records from the start for the matching source. The assembled cycle needs k local endpoint-name checks. In the separated version, each of the k distinct sources is sought once, giving exactly

\[
1+2+\cdots+k=\frac{k(k+1)}2
\]

source-name comparisons. A gives 3 versus 6 navigation comparisons. Initial selection, source auditing, and writing the assignment are common costs and are not included in this difference. This is a comparison of specified readback procedures. An indexed symbolic list or a reader who builds an index can avoid this quadratic scan; constructing that index has its own cost.

## 4. A different native subject: rational real inequalities

### 4.1 Derive the evidence algebraically

For a rational system Ax≤b with unrestricted real variables, a nonnegative vector lambda in the rational m-dimensional space satisfying

\[
\lambda^TA=0,\qquad\lambda^Tb<0
\]

is an obstruction. If x satisfied the source, adding its inequalities with those nonnegative multipliers would give 0≤lambda^T b<0. Conversely, every infeasible system of this kind admits such a certificate; this is the alternate form of Farkas' lemma. [Stanford CS361B notes, Lemma 7.2](https://web.stanford.edu/class/cs361b/files/cs361b-notes.pdf#page=38).

There is a complete finite enumeration for inclusion-minimal infeasible row supports. For every nonempty row set S with |S|≤d+1, where d is the number of variables, compute the rational nullspace of A_S transposed. Retain a strictly positive generator when that nullspace is one-dimensional and its weighted right side is negative.

**Why the enumeration is complete.** Choose a contradiction certificate with minimal positive support S. If the nullspace had dimension at least two, its intersection with the kernel of b_S transposed would have a nonzero vector v. Move the strictly positive certificate in one of the directions ±v until its first coefficient reaches zero. The variable sum remains zero; the weighted right side remains negative; all coefficients remain nonnegative up to that endpoint. This contradicts minimal support. Thus the nullspace is one-dimensional and |S|−1=rank(A_S transposed)≤d. Conversely, a strictly positive one-dimensional nullspace generator cannot have a certificate on a proper subset: extending that certificate by zeros would give a nonproportional nullspace vector. QED.

The code performs this enumeration with exact rational row reduction. This finds the minimal infeasible supports, not necessarily the best drawing for every geometric objective: a mixture of certificate rays can improve some width objectives. The general bounded synthesis search must retain such combinations when its coefficient bounds permit them. The examples below also admit direct optimization over all mixtures.

### 4.2 Derive the geometry from signed records

For a candidate certificate form the native products

\[
c_{ij}=\lambda_i a_{ij},\qquad d_i=\lambda_i b_i.
\]

For each active variable j, put positive magnitudes c_ij on one rail and negative magnitudes −c_ij on another. Identify the variable name across all contributing source rows. Concatenate within each sign and align the two origins. Do the same for the constants. Segment tags retain the original row and multiplier.

Define

\[
P_j=\sum_i\max(c_{ij},0),\qquad
N_j=\sum_i\max(-c_{ij},0),
\]

and P_b,N_b analogously. The native certificate conditions become exactly

\[
P_j=N_j\text{ for every variable},\qquad N_b>P_b.
\]

The physical constructor grammar is the same as in Section 2. Here the useful endpoint identity is a term name across source rows, and concatenation computes coefficient totals. The arrangement transposes the source's row organization into the variables being eliminated. These lengths denote coefficients, **never unknown values of x or y**. No nonnegativity assumption on the native variables has been added.

This requires a genuinely different relationship from assignment tracing. The coefficient-incidence pattern alone is unchanged if a constant bound changes from 3 to 4, yet feasibility can change. A pure connectivity observation cannot distinguish those two right sides. The aligned metric totals can.

### 4.3 An answer-preserving change that removes a variable from the figure

Use the same coefficient matrix in both systems:

\[
A=\begin{pmatrix}-1&0\\0&-1\\1&1\\1&0\end{pmatrix}.
\]

| Row | I: right side (−2,−2,3,10) | II: right side (−2,0,3,1) |
|---|---|---|
| r1 | −x≤−2 | −x≤−2 |
| r2 | −y≤−2 | −y≤0 |
| r3 | x+y≤3 | x+y≤3 |
| r4 | x≤10 | x≤1 |

Every nonnegative cancelling multiplier has the form

\[
\lambda=(\alpha+\beta,\alpha,\alpha,\beta),\qquad\alpha,\beta\ge0,
\]

because cancellation gives lambda_1=lambda_3+lambda_4 and lambda_2=lambda_3.

For I the right-side sum is −alpha+8 beta. It is negative only if alpha>8 beta. Consequently every obstruction uses r1,r2,r3. Its unique minimal infeasible support is {r1,r2,r3}, with multipliers (1,1,1,0).

For II the right-side sum is alpha−beta. Negativity requires beta>alpha, so every obstruction uses r1,r4. Its unique minimal infeasible support is {r1,r4}, with multipliers (1,0,0,1).

![Coefficient cancellation figures I and II.](inequality_figures.png)

The reader of I sees equal endpoints in the x and y lanes, then a negative constant rail extending one unit beyond the positive rail. The native readback is

\[
(-x)+(-y)+(x+y)\le-2-2+3,
\quad\text{hence }0\le-1.
\]

In II, the y lane disappears because no selected row contributes a y coefficient. Its readback is

\[
(-x)+x\le-2+1,
\quad\text{hence }0\le-1.
\]

Both answers are infeasibility. The mathematical reason changes, and the source support and number of spatial comparisons change with it: seven coefficient segments and three endpoint comparisons in I, versus four segments and two comparisons in II. These counts exclude source auditing, reading the legend, and writing the recovered weights.

For these two systems, mixtures cannot improve width either. Normalize the strict gap to one. In I, alpha−8 beta=1 and the negative constant width is 4+34 beta. In II, beta−alpha=1 and that width is 2+4 alpha. The scale must be at least one to preserve a unit gap. Hence the displayed rays uniquely minimize width within this signed-segment language; this conclusion does not rely on searching only minimal supports.

The omitted rows are soundly omitted: the retained inequalities alone contradict one another. Minimality is independently inspectable by deletion witnesses satisfying all remaining source rows.

| System | Deleted row | Feasible point after deletion |
|---|---|---|
| I | r1 | (1,2) |
| I | r2 | (2,1) |
| I | r3 | (2,2) |
| II | r1 | (1,0) |
| II | r4 | (2,0) |

As a further check against an encoded verdict, change only I's r3 bound from 3 to 4. The constant endpoints then coincide; the strict obstruction vanishes. The native point (2,2) satisfies all four inequalities. A harmless exchange or renaming of variable names, in contrast, merely permutes or renames coefficient lanes and preserves the certificate supports and costs.

### 4.4 Exact physical-fit condition

For any candidate certificate let g=N_b−P_b>0, let ell_min be the least nonzero segment length, and let

\[
W_0=\max(P_1,N_1,\ldots,P_d,N_d,P_b,N_b).
\]

If every nonzero segment and the strict gap must have physical length at least epsilon, the least uniform scale is

\[
s_{\min}=\max\left(\frac{\epsilon}{\ell_{\min}},\frac{\epsilon}{g}\right).
\]

The coefficient lanes fit a width allowance W exactly when s_min W_0≤W, provided the height and separately budgeted labels fit. The necessity follows from the smallest segment and strict gap; at that scale every other segment and gap passes, proving sufficiency. For an exact epsilon-spaced lattice, divide all rational lengths by their rational greatest common divisor before scaling; this can demand more width. Both calculations are implemented.

This is a native, checkable condition for useful starting material. A tiny algebraic certificate with an imperceptibly small residual can fail it.

### 4.5 Arrangement ablation

![The same constant pieces concatenated and separated.](arrangement_ablation.png)

III and IV preserve every source tag, sign, exact length, and mathematical premise. Only the second negative segment has been relocated. The variable cancellations are identical to I in both cases.

In III, one comparison of the complete constant endpoints recovers the strict sign. In IV, comparing either negative segment with the positive segment cannot establish the sign of their sum. The reader must perform at least the missing concatenation in the declared program: add 2+2 arithmetically, or relocate the second segment so it starts at the first segment's endpoint, then compare. This costs one additional Add or Move.

The relevant lower bound has a precise scope. An observer limited to the separate segment order relations sees the same pattern when the two negative lengths are 2,2 and the positive length is either 3 or 5: both negative lengths are equal and individually smaller than the positive length. The sum comparison has opposite truth values. Thus those uncombined order observations alone cannot justify it. Numeral arithmetic restores the missing information at its charged cost. No claim is made that every unrestricted mathematical reader becomes slower.

## 5. Why source support and arrangement must be selected jointly

Consider the independently specified system

\[
-z\le-10,\quad z\le9,\quad
-x\le-2,\quad-y\le-2,\quad x+y\le3.
\]

It has two minimal infeasible supports: the first two rows, and the last three rows. Under the signed-segment language above, a uniform scale, a minimum visible segment and gap of one unit, and width allowance four units, the smaller support is unusable.

The two-row explanation has constant totals 9 and 10, with gap one, and therefore needs width at least 10. The three-row explanation has totals 3 and 4 with gap one and fits width four. Selecting the fewest source rows and only then attempting a drawing chooses the wrong explanation under these conditions.

This conclusion also checks all certificate mixtures for this particular system. The cancelling multipliers are

\[
(\alpha,\alpha,\beta,\beta,\beta),\qquad\alpha,\beta\ge0.
\]

Normalize their strict residual to one: alpha+beta=1. The negative constant total is

\[
10\alpha+4\beta=4+6\alpha.
\]

Thus every alpha>0 exceeds width four even before the minimum-segment constraint is checked. Only the three-row explanation fits. This is a joint mathematical decision, not a post hoc choice of which drawing looks nicer.

The language qualification matters. Add a charged operation that cancels a common constant prefix, or introduce z'=z−9 with its defining equation, and the two-row obstruction can be compressed. Such a resource extension is legitimate. Its auxiliary definition, verification, legend, and construction must be counted, and the joint optimization rerun. The width-four result does not prohibit all possible depictions of the two-row proof.

## 6. What identical explanatory evidence cannot choose

Take the native polynomial

\[
P=ac+ad+bc+bd
\]

in the free commutative semiring on a,b,c,d. Ask for its two linear factors. Two explanations are

\[
P=a(c+d)+b(c+d)=(a+b)(c+d),
\]

\[
P=c(a+b)+d(a+b)=(c+d)(a+b).
\]

Both use the same four source monomials and three distributivity contractions. Both exclude exactly the same 15 alternatives obtained by deleting a nonempty subset of the four monomials: the four monomial coefficients of the product are all one, so any such deletion makes the formal polynomials unequal.

Now fix a one-dimensional reader: four distinct single-use term cards on a line, with a one-act first contraction allowed only between adjacent cards having a common letter. Extracting the unit factor 1 does not count as a first contraction. A nonadjacent pairing requires an additional relocation or nonlocal comparison.

The first explanation requires contacts

\[
\{ac,ad\},\ \{bc,bd\};
\]

the second requires

\[
\{ac,bc\},\ \{ad,bd\}.
\]

Their union has four edges, forming a cycle. A line of four distinct cards has only three adjacency edges. Therefore no such line supports both explanations at their individual three-contraction minima. Their supports, excluded alternatives, and scalar proof lengths are identical; their useful physical adjacencies are incompatible on that resource.

![Two one-dimensional choices and a two-dimensional realization.](factor_contact_figures.png)

VII permits the first pairings; VIII permits the second. If the brief accepts any one factorization, either is a complete solution, and a declared tie-break settles the choice. Nonuniqueness alone is not an impossibility of construction.

If the desired figure must retain both routes at their minimum local cost, the obstruction identifies a sufficient added resource: a second spatial dimension. For positive a,b,c,d, use cumulative boundaries

\[
x=(0,c,c+d),\qquad y=(0,a,a+b).
\]

They construct IX, whose four cells have areas ac,ad,bc,bd. All four required contacts now exist. Either pair of row merges or pair of column merges can be followed by the final merge; the outer side lengths give the factors a+b and c+d.

This derives the familiar rectangle from the competing contact requirements and then verifies its metric interpretation. It does not begin by prescribing a rectangle renderer. The area/product rule is additional reusable reader knowledge and is charged in the legend. The actual image uses a=1,b=2,c=2,d=1, but the cumulative-boundary construction works for every positive choice. The formal polynomial identity follows directly by distributivity; a single numerical area measurement is not being used as a proof of a symbolic identity.

The exact negative conclusion is therefore: **an extensional explanation-versus-alternative table does not determine which physical joins should be available.** A readback requirement or an additional resource resolves the choice. The stronger claim that no useful figure can be constructed would be false here.

## 7. Payoff against the strongest elementary alternatives

### 7.1 Ordinary explanations, whole-instance drawings, and certificates

| Task | Short ordinary explanation | General-purpose subject drawing | Literal solver certificate | What the constructed arrangement adds |
|---|---|---|---|---|
| A versus B | Follow ownership of each taken job; in B, worker 3 has only its reference job | Bipartite worker/job graph with all permitted edges | One alternative assignment | Contraction through the reference bijection makes every remaining arrow a nonreference handoff; closed tracks expose the complete permitted dependency |
| C | State the two rotations, prove every branch returns along one of them, and note their common worker | Full bipartite permission graph | One rotation, or an unexplained list of the three assignments | The common junction exposes the conflict between choosing both cycles and preserves the disjunction when worker 3 changes |
| I | From x≥2 and y≥2 infer x+y≥4, contradict x+y≤3 | All four halfplanes in the x,y plane | Multipliers (1,1,1,0) | Source products are grouped by eliminated variable; matching endpoints perform cancellation and concatenated constants expose the residual |
| II | x≥2 contradicts x≤1 | Four halfplanes, including two unnecessary inequalities | Multipliers (1,0,0,1) | The unused variable and unused premises receive no coefficient lanes; the remaining two comparisons suffice |
| Polynomial | Apply distributivity in either order | A generic expression tree | The factorization (a+b)(c+d) | The four cell contacts support both local factor-extraction routes without rearranging cards |

The ordinary explanations in this table are serious competitors. In particular, II needs only one sentence, and I needs one addition of the lower bounds. There is no demonstrated total-effort saving for a one-time reader of these tiny examples. A symbolic list arranged in cycle order can match the graph's navigation cost; a transposed signed coefficient table can reproduce the strip checks. The useful achievement is a verified redistribution of work into layout, with explicit dependence or cancellation available to inspection.

A literal multiplier vector already selects the proof, but does not execute its coefficient sums. A literal alternative matching establishes existence, but does not establish that all other possible changes have been considered. Those are the precise gaps supplied by the constructed arrangements and their coverage checks.

Under a simple semantic-mark tariff, the generic bipartite assignment graph uses 2n points and |E| strokes. The reference-contracted drawing uses n points and |E|−n strokes: 2n fewer primitives, while retaining the original job interpretation in the legend. This is a count under a stated tariff, not a claim that all its labels occupy the same physical width.

### 7.2 Finding the figure is not free

For assignments, forming the reference-owner map and nonreference relation takes a pass through the source. The verification program independently enumerates at most n! assignments and checks n choices per assignment. That exhaustive check is not needed merely to construct the relation. The number of simple directed cycles can reach

\[
\sum_{k=2}^n {n\choose k}(k-1)!,
\]

as witnessed by the complete loop-free directed relation: choose the k workers and a cyclic ordering. A complete dependence readback may therefore require substantial preprocessing. The tractable sufficient patterns in Section 3 avoid that growth.

The implemented small layout search examines 9!/(9−k)! placements for a connected set of k≤5 worker points, then checks incidences and crossings. The exact production count for A, B, and C is 504+72+15,120=15,696.

For m inequalities in d variables, the minimal-support enumeration examines

\[
\sum_{k=1}^{\min(m,d+1)}{m\choose k}
\]

row subsets and performs rational elimination on each. That is 14 subsets for I or II and 30 for the five-row, three-variable joint-choice example. Rational arithmetic and the bit lengths of coordinates and weights are additional costs. The general bounded geometry search can be much larger than these examples; no efficient unrestricted invention algorithm is claimed.

After production, I uses three geometric endpoint comparisons and II uses two, plus the explicitly separated source, legend, and output costs. The constant-piece ablation adds one arithmetic addition or relocation. The cycle ablation replaces k local matches by k(k+1)/2 comparisons for the stated fallback program. These are the exact benefits the analysis establishes.

If N=1, an expensive production cost may dominate. If the goal is a single-use explanatory drawing, that can still be an acceptable tradeoff: the page makes a native relationship available to a cheap physical observation. It is not a claim that the total computation or total human time was reduced.

## 8. Verification and scope

### 8.1 Executed checks

`assignment_check.py` independently compares native permutation enumeration with cycle-family enumeration and compares conditional forcing computed in both ways. It checks every one of the 2^12=4,096 four-worker permission relations with all diagonal pairs allowed. Totals are 16,640 feasible assignments and 11,776 simple directed cycles. It also checks independent worker/job renamings, all input-row orders for the displayed examples, and the failure of global minimum changed supports.

`linear_check.py` checks all displayed certificates exactly, the deletion witnesses, the feasible repaired system, the joint-width example, rational-weight cases, duplicate rows, zero-dimensional cases, and variable-name/column permutations. It agrees with an independent exact interval-feasibility procedure on all 820 one-variable systems of at most three rows drawn from the nine coefficient/right-side pairs in {−1,0,1} squared.

`build_figures.py` obtains the exchange relations and minimal infeasible supports from the native data, builds the signed coefficient products, computes the bounded assignment placements, and emits SVG, PNG, the source inputs, a build record, and a standalone reader sheet. Its figure names are neutral panel identifiers. It prints no feasibility verdict in the reader sheet.

An independent AI reader was given only that sheet and its five figures, with no producer code, report, or computation trace. It recovered all four assignment lists and their forcing sets, both original-row multiplier obstructions, and the additional acts required by both ablations. It also identified that the unit-multiplier legend supplies that part of the witness; this report explicitly accounts for it. Its observations prompted clearer legend wording, exclusion of trivial factor-1 contractions, and exact arrow-to-node clipping. This is a readback check, not a human study or evidence of reading-time superiority.

### 8.2 Limits that are conclusions, not deferred claims

- A successful figure is relative to the reader operations and native question. Existence-only and forced-dependence tasks demand different evidence.
- Source support alone does not determine the best spatial realization; Section 5 proves a concrete failure.
- Exclusion evidence alone does not determine a preferred contact pattern; Section 6 supplies matching evidence, a resource obstruction, and its resolution.
- A finite physical budget can reject a mathematically valid certificate because of page width, resolution, or unresolvable incidence. Such a result excludes that resource model, not every possible picture.
- A total method for every arbitrary exact native specification is unavailable if it must always supply a terminating correct readback. Applying it to exact program-transition rules and the halting question would decide halting: a program that loops precisely when that decision says it halts yields the diagonal contradiction. This does not affect the finite assignment or rational-linear classes proved here.
- The delivered implementation does not claim automatic discovery of its semantic adapters for arbitrary subjects. The two adapters are fully derived, their work is counted, and both use the same signed-incidence and endpoint-construction rule. Beyond those adapters, bounded synthesis remains a theorem relative to an explicitly supplied decidable native proof kernel.

No mathematical case or requested readback in this report is left as an unchecked conjecture. The unrestricted and resource-dependent boundaries are stated as such rather than reported as an unproved universal positive result.

## 9. Files and reproduction

The source checkers require Python 3.10 or newer and only the standard library. Figure generation additionally requires matplotlib; the executed version was 3.10.8.

Run from the extracted directory:

```sh
python3 assignment_check.py
python3 linear_check.py
python3 design_check.py
python3 build_figures.py
```

Open `Q181-reader.html` for the sheet with no printed verdict or producer trace. The report gives the answers separately. The JSON files preserve the native inputs and exact checks; the SVG files provide scalable figures.

## Sources and relation to the linked brief

The mathematical results specific to the examples are proved in this report and reproduced by the code. The following sources fix the surrounding design problem and the standard linear alternative used above.

1. Anthony Hart, [Instance depictions and native readback](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/docs/domain-problems/instance-views.md), pinned revision 5b36095. The distinctions between a native state, an auxiliary construction, a selected witness, and the information retained by a view are maintained here.
2. Anthony Hart, [Auxiliary objects under specified reader programs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/docs/domain-problems/discovering-auxiliary-objects.md), pinned revision 5b36095. Its equal-source competing supports motivate the explicit treatment of ties, coverage, and reader-relative costs.
3. Anthony Hart, [Visual inference baselines](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/docs/domain-problems/visual-proofs.md), pinned revision 5b36095. This report distinguishes native mathematics, derived geometric quantities, physical observation, and the licensing inference; it also gives the requested changes of reason and an independent subject.
4. Serge Plotkin, [CS361B — Advanced Algorithms, Section 7.1, Lemma 7.2](https://web.stanford.edu/class/cs361b/files/cs361b-notes.pdf#page=38). The alternate Farkas theorem used for completeness of rational linear-inequality obstruction search.
