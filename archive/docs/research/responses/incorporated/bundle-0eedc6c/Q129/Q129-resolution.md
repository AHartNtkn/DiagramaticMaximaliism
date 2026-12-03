# Q129 resolution — Discovering what visible relationships establish

## 1. Result

**The requested construction exists for an explicitly defined, unbounded class.** A single procedure obtains candidate locations from sampled colors, derives their mathematical consequences by comparing all legal sources, returns counterexamples to invalid readings, and selects improvements from a declared collection of layout and inspection changes. It receives no list of important positions, no assignment of a cue to a proposition, and no defect detector chosen for a subject.

The class has two drawing media: colored digital wire paths and colored rectangles. The same geometric discovery and semantic analysis code processes both. Its result distinguishes three independent questions:

1. Can a relation disappear in another legal drawing of the same source?
2. What required source facts does the relation itself establish?
3. Does an observation experiment lose a required distinction or require more inspections?

These questions must not be collapsed into mutually exclusive labels. An optional relation can still provide redundant valid evidence. A relation that does not determine an answer need not interfere with reading the rest of the image.

The construction proves these exact worst-case inspection costs for every positive integer $n$:

| Drawing and required answer | Permitted observations | Least worst-case samples |
|---|---|---:|
| $n$ independent two-wire matchings | Pitch $1$ | $n$ |
| Their complete two-event histories | Pitch $1$ | $2n$ |
| Coverage by $2n$ rectangular tiles, independent unknown row orders | Pitch $1$ | Impossible |
| The same coverage task and row orders | Pitch $1/4$ | $2n$ |
| Coverage after the entire coarse raster has been acquired | Retain coarse values; acquire fine samples | $n$ additional samples |

The last line costs $8n+n=9n$ samples for that entire discovery-and-refinement protocol. It is not the optimum from scratch, which is $2n$. Finest sampling pitch is a separate resource.

Two decisive controls are established:

- The **same wire raster**, with the same two visible overlaps, gives a local exchange witness under a history convention and no local matching-bit consequence under a matching convention.
- A **valid area partition and a failed partition have identical complete coarse rasters**. Consequently every function counting apparent coincidences gives them the same score. A new physical sample in the missed interval separates them.

The proofs below cover all $n$. The executable replay enumerates $n=1,2,3$, produces 15 rendered examples, and checks 336 legal source/layout cases. Those finite checks supplement the proofs; they are not the argument for unbounded $n$.

![Exact sampled drawings and their different readings](figures/overview.png)

## 2. What is supplied, and what is withheld

### 2.1 Public inputs

For each known positive integer $n$, the experiment supplies:

- a finite, effectively enumerated set $S_n$ of legal sources;
- a mathematical question $q_n$, including its answer type;
- the complete permitted source-to-drawing construction, including its legal layout choices;
- a calibrated rectangular viewport, the sampling convention, the visible palette, and permitted acquisition modes;
- a task-neutral geometric language, described in §3;
- a collection of permitted interventions, described in §8.

The union over all positive $n$ is the chosen effective class. The number of independent matching bits, history events, tiles, and potential coverage failures has no fixed bound.

The reader knows the relevant source class and rendering convention, the question, the public $n$, and the viewport calibration. The reader does not know the actual source, layout seed, rectangle widths, event bits, source identifiers, or renderer execution trace. The public $n$ identifies the actual legal slice; it is not an analyst's arbitrary search cutoff.

The analyst may inspect the renderer to prove the correspondence between a visible relation and a source fact. The analyst's access does not become a reader inspection. A reported source counterexample is an audit certificate, not additional information silently given to the reader in the measured experiment.

### 2.2 Common physical observation model

The drawing is a planar color field with four distinguishable states:


| Value | Visible color | Pigment membership |
|---:|---|---|
| 0 | White | Neither pigment |
| 1 | Orange | First pigment |
| 2 | Blue | Second pigment |
| 3 | Purple | Both pigments |

The two-pigment channel is explicit. One sample returns one of four symbols; this is at most two bits. A purple sample does not reveal an invisible mark identifier.

At pitch $p$, the permitted sample centers are

\[
\left((j+\tfrac12)p,(k+\tfrac12)p\right).
\tag{1}
\]

The grid origin and viewport are fixed. There is no free translation of the grid, arbitrary continuous point query, antialiasing average, or access to vector coordinates. The supplied acquisition modes are $p=1$ and $p=1/4$. A baseline experiment can restrict the reader to one mode; changing that restriction is explicitly reported as an inspection intervention.

Each newly acquired sample costs one. Reusing an acquired value costs zero. The resource report is **(finest pitch used, number of acquired samples)**; it does not assign an unsupported economic price to a precision upgrade. Arithmetic, memory, source-independent compilation, and processing of acquired values are free in the inspection model. The finite discovery computation has a separate complexity bound in §4.5.

An observation transcript consists only of queried sample coordinates and returned colors. The next coordinate of an adaptive strategy is a function of the public convention and that transcript. It cannot depend on the unknown source or on an uncharged analyst-selected location.

The full raster acquisition costs are

\[
580n\quad\text{for wires at }p=1,
\qquad 8n\quad\text{for areas at }p=1,
\qquad128n\quad\text{for areas at }p=1/4.
\tag{2}
\]

The discovery program pays this full acquisition cost for each inspected example. Its later certificate coordinates do not retroactively make discovery a one-sample process. A reader receiving those coordinates as input-dependent advice would be using an additional channel.

### 2.3 No supplied diagnoses

The source files give event histories or intrinsic tile dimensions and legal layouts. They do not give crossing coordinates, seam coordinates, gaps, “good” marks, “bad” marks, source-element-to-SVG-ID bindings, or tests for interference. Names in example filenames are descriptive labels ignored by discovery.

`engine.discover(raster, support_bound)` receives only the finite sampled color array and the common support bound. It does not import the source models. Source semantics enter afterward through the list of legal source/raster pairs.

The allowed width alphabet and drawing conventions are substantive assumptions. They restrict which sources a reader must consider; they do not assign meanings to particular discovered samples. The limitations when these assumptions are relaxed are explicit in §11.

## 3. Discovering relations in the finished raster

### 3.1 Fixed geometric language

The implementation enumerates the following predicates at every eligible position of the acquired raster. Each predicate has a finite set of sample coordinates as its support.

| Predicate | Meaning in the sampled drawing | Support |
|---|---|---:|
| Sample equality | A specified sample has its observed palette value | 1 |
| Pigment intersection | A sample has value 3 | 1 |
| Adjacency | Two horizontal or vertical neighbor samples have different, nonzero values | 2 |
| Boundary alignment | Two such adjacency segments lie on the same grid line | 4 |
| Separation | A straight run of zero samples is bracketed by different nonzero samples | Run length plus 2 |

All eligible positions are scanned. Adjacency segments are grouped by grid-line coordinate; all pairs in each group are considered. Maximal zero runs are found in every row and column. The replay uses support bound 6. This bounds separation length but does not preselect its location. Sample equality remains in the language so that a simpler certificate discovered elsewhere is not suppressed.

The relation predicates deliberately do not retain all information in their support. For example, adjacency holds for both orange–blue and blue–orange. Boundary alignment does not demand equal pigment order on the two boundaries. The evidence record retains the exact acquired colors separately.

The directly discovered facts are about **samples**. Adjacency of unequal colors is not automatically physical contact. A mixed sample is not, by itself, a theorem about an arbitrary continuous curve crossing. Stronger interpretations are proved from the legal rendering convention in §§5–6.

### 3.2 Geometric certificates

For a relation $r$ found in raster $z$, let $E_r$ be its listed sample support. The predicates above have the property

\[
y|_{E_r}=z|_{E_r}\implies r(y)=r(z)
\quad\text{for every palette raster }y\text{ on the same grid}.
\tag{3}
\]

This is a geometric certificate independent of legal sources: the predicate definitions inspect only those coordinates, while the coordinate equalities expressing grid-line alignment are public arithmetic facts. The checker verifies the support's geometric form as well as its palette values.

Finding $E_r$, acquiring $E_r$, and interpreting $r$ are different operations. The full scan finds the locations. Equation (3) says what can subsequently be checked there.

### 3.3 Deriving meanings rather than supplying them

Write

\[
\Omega_n=\{(s,z):s\in S_n, z\text{ is a permitted raster of }s\}.
\]

For a relation asserted true, compute

\[
K_r=\{q_n(s):(s,z')\in\Omega_n,\ r(z')\},
\tag{4}
\]

and, separately, the answer set justified by its exact acquired support,

\[
K_{E_r,z}=\{q_n(s):(s,z')\in\Omega_n, z'|_{E_r}=z|_{E_r}\}.
\tag{5}
\]

Equation (5) can be strictly stronger than (4). With possible rasters orange–blue and blue–orange assigned different answers, adjacency holds in both, although reading the ordered colors distinguishes them. The replay has a regression test for this distinction. It does not credit an adjacency relation with information carried only by pigment order.

The procedure returns both sets. A nonconstant complete answer is warranted by the relation exactly when $K_r$ is a singleton. For a vector-valued question, the procedure also returns every coordinate that varies over the full source class but is fixed throughout $K_r$:

\[
\operatorname{Facts}(r)=
\{(j,a):\forall v\in K_r, v_j=a,
\quad\exists v,w\in q_n(S_n),\ v_j\ne w_j\}.
\tag{6}
\]

Thus a crossing may prove one required history event without determining the complete history. The full set $K_r$ is retained even when it expresses information not summarized by coordinate equalities.

For any proposed inference $r\Rightarrow q_n\in A$, the finite check is

\[
K_r\subseteq A.
\tag{7}
\]

If it fails, enumeration returns an actual legal source and raster with $r$ true and answer outside $A$. No statistical association is substituted for universal implication over the declared class.

### 3.4 Optionality, insufficiency, and interference

An optionality certificate consists of a source $s$ and two of its legal drawings $z,z'$ with $r(z)\ne r(z')$. The source coordinates in a counterexample remain audit data, unavailable as reader observations.

This certificate alone establishes only that the specific relation is not forced by that source. A location-specific relation can disappear by relocation, so the concrete controls additionally check the intended geometric change: both wire intersections disappear in the straight matching, and the two selected area seams cease to align.

If $|K_r|>1$, the relation alone is insufficient. This does **not** prove that the full drawing is ambiguous. Actual loss of a required distinction requires two legal cases satisfying

\[
q_n(s)\ne q_n(s'),\qquad
z(p)=z'(p)\text{ for every permitted sample }p.
\tag{8}
\]

Every adaptive reader then obtains the same transcript on both cases, by induction on the number of samples. The reader cannot answer both correctly.

A finite inspection-cost increase is another valid impairment certificate, provided both costs concern the same task, source possibilities, and declared changes of convention. The next section computes those costs exactly.

## 4. Uniform construction and proof

### 4.1 Exact least inspection cost

Let $B\subseteq\Omega_n$ be the possibilities remaining after a transcript. Querying pixel $p$ partitions it into

\[
B_{p,a}=\{(s,z)\in B:z(p)=a\}.
\]

For unit-cost samples define

\[
C(B)=
\begin{cases}
0,&q_n\text{ is constant on }B,\\
\displaystyle\min_{p\text{ splitting }B}
\left(1+\max_{a:B_{p,a}\ne\varnothing}C(B_{p,a})\right),&\text{otherwise}.
\end{cases}
\tag{9}
\]

An empty minimum is $+\infty$. Constant queries are omitted because they provide no information and have positive cost.

**Theorem 1 — Exact decision cost.** Equation (9) terminates by finite dynamic programming and equals the least worst-case number of permitted inspections by any deterministic exact reader. It returns a common optimal decision tree when the cost is finite.

**Proof.** Every child of a splitting query is a strict subset of $B$. Induct on $|B|$. A nonterminal correct tree must first choose some permitted query $p$. Its worst continuation is at least the maximum of the optimal costs for its nonempty answer subsets; adding its first sample yields the lower bound in (9). Conversely, choose a minimizing query and attach optimal child trees supplied by induction. A homogeneous subset needs no further query. A nonhomogeneous subset on which no query splits is indistinguishable and has infinite cost. These cases exhaust the finite subsets. □

Random choices do not remove an exact ambiguity in (8). The cost theorem itself concerns deterministic, worst-case, zero-error strategies; it makes no assertion about bounded-error or distributional variants.

### 4.2 Certificates do not replace search strategies

For each reported relation, the code enumerates subsets of its acquired support and returns a minimum cardinality subset determining the complete answer, if one exists. This number is a certificate size for that actual observation. It is not $C(\Omega_n)$.

For example, a negative area answer has a one-pixel certificate when a white fine sample is known. Discovering the correct location without source-dependent advice is governed by (9). A particular wire history can also have a one-pixel certificate even though the worst-case cost of reading its two events is two.

### 4.3 Complete procedure

For each public $n$, the procedure:

1. Enumerates every legal source/layout pair and samples its drawing at each permitted mode.
2. Acquires the actual raster and generates all candidates in §3.1 from its colors.
3. Supplies the geometric certificate (3) for every candidate.
4. Computes the separate relation and support answer sets (4)–(5), the consequences (6), and counterexamples (7).
5. Searches same-source rendering alternatives for optionality certificates.
6. Searches for complete-observation collisions (8) and computes exact decision costs and readers by (9).
7. Applies every permitted intervention, rebuilds its possibility set, and repeats the same checks.

Neither step 2 nor the predicates in step 3 branch on a source name or drawing medium. Step 1 necessarily uses the supplied source semantics and renderer; deriving their correspondence was explicitly allowed in the request.

### 4.4 Soundness and completeness

**Theorem 2 — Uniform finite-slice discovery.** For every positive $n$, the construction terminates and is sound and complete for the following finite search spaces: the specified geometric predicates and supports, the legal source/layout pairs, the permitted point inspections, and the enumerated interventions.

**Proof.** All sets are finite and their enumerators terminate. Every eligible support for the fixed predicates is visited by the raster scans and grid-line grouping. Equation (3) verifies each geometric assertion. Exhaustive evaluation over $\Omega_n$ makes (4)–(7) exact. Searching the finite alternatives decides whether a same-source optionality certificate or full-raster ambiguity certificate exists and returns one when it does. The replay records an optional alternative or its absence for every discovered relation, highlights three selected layout controls, and returns one ambiguity pair per impossible experiment; it does not enumerate every possible certificate. Theorem 1 gives exact decision costs. Applying the same finite checks to each intervention gives complete comparison within that menu. These arguments use no bound on $n$, so one algorithm applies uniformly to the unbounded union. □

This is not a claim that finite checking of three values of $n$ proves all instances. It is a proof about the terminating enumerators; §§5–7 additionally prove closed-form costs and semantic correspondences for every $n$.

### 4.5 Resources and explanatory scope

Let $N=|\Omega_n|$, $P$ be the number of query pixels, $F$ the number of generated predicates, $b$ the support bound, and $a$ the maximum encoded source or answer length, at least one. Here $N=4^n$ for each experiment. A direct table costs $O(NP)$ color entries. Candidate generation has an $O(P^2)$ worst-case bound because of boundary-segment pairs. Relation, optionality, support-minimum, and partial-answer analysis together admit the conservative bound $O(F2^bN^2(b+a)\log(N+2))$, counting each coordinate or palette access as one operation and allowing linear work in those lengths for comparison and conservatively allowing quadratic finite-set processing rather than assuming ideal hashing. For (9), at most $2^N$ subsets are evaluated; direct partitioning gives $O(PN2^N)$ operations if answer tests and finite-set operations are unit-cost. Allowing linear answer comparisons and conservatively charging linear work for each $N$-bit set operation gives the looser bound $O(PN^2(a+1)2^N)$. These bounds concern finite table operations, not machine-level bit complexity of arbitrary rational source arithmetic; source evaluation and output encoding incur their own costs.

These are decidability and exactness bounds. They do not promise an efficient general-purpose visual analyzer. The exhibited compiled readers have the linear inspection bounds in §1. The replay uses query-partition deduplication and memoization, but no polynomial-time claim depends on those optimizations.

Exact full-raster equality could trivially serve as a lookup key for any distinguishable task. The report does not count that as explanatory relational discovery. It separately presents the bounded geometric predicates, their located evidence, and their derived source consequences. Failure to find a useful predicate in this grammar does not establish that no other visual explanation exists.

## 5. Wire drawings: matching and history

### 5.1 Sources and renderers

There are $n$ independent panels, each 29 units wide and 20 units high. In panel $i$, orange starts at row 4 and blue at row 12. The left-to-right coordinate supplies time only in the history convention.

A matching source is $p\in\{0,1\}^n$, with $p_i=0$ for identity and $p_i=1$ for the transposition of the two endpoints. A rendering chooses a layout bit $a_i$ and sets $b_i=a_i\oplus p_i$. The two route changes are therefore $(a_i,b_i)$. Both choices of $a_i$ are permitted for every source. The required answer is the whole matching vector.

A history source is the sequence $((a_i,b_i))_{i<n}\in(\{0,1\}^2)^n$. Each bit says whether the two lane occupants exchange in that time interval. Its drawing uses the same path constructor; its required answer is all $2n$ event bits, in panel and time order. The two histories with the same endpoint permutation remain different sources.

For local integer column $x\in\{0,\ldots,28\}$, the orange cell row is

\[
r_{a,b}(x)=
\begin{cases}
4,&0\le x\le4,\\
4+a(x-4),&4\le x\le12,\\
4+8a,&12\le x\le16,\\
4+8a+b(1-2a)(x-16),&16\le x\le24,\\
4+8(a\oplus b),&24\le x\le28.
\end{cases}
\tag{10}
\]

The values agree at overlapping endpoints of these intervals. Blue occupies row $16-r_{a,b}(x)$. Add $20i$ to each row in panel $i$. Paint the corresponding unit squares with the two pigments; use their superposition on a sampled square receiving both. Diagonal neighboring cells are the stated drawing convention for a diagonal path. The reader does not reconstruct an unspecified smooth curve between samples.

Every rendered ink path denotes a specified source edge or trajectory. No extra crossing symbol is added. The overlap arises from their placements.

### 5.2 Discovered intersections and exact correspondence

Scanning for pigment intersections finds the following local cell positions whenever their event bits are 1:

\[
c_0=(8,8),\qquad c_1=(20,8).
\]

Here the two-character word $ab$ denotes the ordered bits $(a,b)$, not their product. These are output coordinates of the scan, not input sites. Their physical centers are $(17/2,17/2+20i)$ and $(41/2,17/2+20i)$. The following table follows by direct substitution in (10):

| Ordered event bits $ab$ | Color at $c_0$ | Color at $c_1$ | Color at endpoint $e=(28,4)$ | Matching bit |
|---|---:|---:|---:|---:|
| 00 | 0 | 0 | 1 | 0 |
| 01 | 0 | 3 | 2 | 1 |
| 10 | 3 | 0 | 2 | 1 |
| 11 | 3 | 3 | 1 | 0 |

For a first event, the four diagonal neighbor cells of $c_0$ have orange/blue order reversed from its left to its right. The same holds for $c_1$. This checks the geometric crossing interpretation for the specified digital-path convention. The four-arm check uses five acquired pixels if performed directly; the single purple sample is already a valid event witness under the legal-renderer promise.

### 5.3 Optional relation and failed inference

In matching semantics, source $p_i=0$ permits drawings 00 and 11. Both visible intersections disappear in the first drawing. Every required endpoint incidence is preserved. The colors at $e$ are identical.

A local purple sample at $c_0$ is compatible with both 10 and 11. The matching answers are respectively 1 and 0. Thus

\[
\text{“local overlap at }c_0\text{”}\not\Rightarrow p_i=1,
\]

and it does not imply $p_i=0$ either. These are explicit source-level counterexamples. Under history semantics the same predicate entails $a_i=1$. The uniform engine obtains this difference solely from the different source-answer sets.

The exact same raster 11 has intersection count two in both experiments. The local relation has no matching-bit consequence and does prove a required history fact. Histories 10 and 01 also have equal intersection count one but require different temporal answers. The located evidence distinguishes them.

The **whole** set of event observations can determine matching parity. Two observed crossings establish identity in this family. Therefore the result does not assert that every optional crossing is useless in every context. For the single matching-bit task with budget one, the local mixed sample is not a certificate, whereas the endpoint sample is.

### 5.4 Matching cost and lack of a measured penalty

**Proposition 3.** Reading all $n$ matching bits has exact worst-case cost $n$.

**Proof.** Inspect $e_i=(28,4+20i)$. Its color is 1 exactly when $p_i=0$, and 2 exactly when $p_i=1$, giving an $n$-sample reader. If no sample was taken in panel $j$, changing that panel's matching bit preserves the transcript and changes the answer. Thus every correct strategy must inspect every panel at least once. □

The same endpoint strategy works for straight and crossing-rich legal routes. Removing the optional double crossing establishes no inspection improvement: the optimum remains one per independent panel. The optional relation is still reported. No human-attention penalty is asserted.

### 5.5 History cost

**Proposition 4.** Reading the whole history has exact worst-case cost $2n$; reading a designated event bit has exact cost one.

**Proof.** Query both centers $c_0,c_1$ in each panel; the table gives the upper bound. A single designated bit is nonconstant and is read at its center.

For the full-history lower bound, every single pixel has at most three different color outputs over 00, 01, 10, 11. Before the second ramp it depends only on $a$; after that ramp it depends only on $a\oplus b$. During the second ramp set $d=x-16$. The four orange rows are $4,4+d,12,12-d$. Away from their common central coincidence, the possible colors at a fixed pixel belong to $\{0,1,2\}$; at the coincidence they belong to $\{0,3\}$. Hence some answer to any first query remains compatible with at least two histories.

An adversary chooses such an answer independently in every first-queried panel. Observations in another panel give no information about these independent choices. At least a second query in every panel is required on this adversarial path, proving $2n$. □

This is a worst-case bound. At cell $(18,4)$, orange uniquely identifies history 00, blue uniquely identifies 10, and white leaves 01 and 11. Some actual histories have one-pixel complete-answer certificates. The discovery output retains those certificates; it does not falsely make the crossing centers necessary.

### 5.6 Removing a sample is not necessarily removing evidence

Deleting just the purple square need not destroy the event information: neighboring colored samples can still reveal the lane exchange. The result therefore makes no impairment claim based on deleting that square alone.

An endpoint-only rendering of a history would identify 00 with 11 and 01 with 10. Under that changed convention the source history is not recoverable, even though the matching is. Its possibility set must retain both histories, rather than interpret the simplified route using the faithful-history convention. This observation follows from the four-row table; the area experiment below supplies the executed impairment and repair.

## 6. Wire-free area drawings

### 6.1 Source dimensions, layout choices, and question

An area source has $n$ rows. Row $i$ specifies two distinct rectangular tiles with intrinsic dimensions

\[
A_i:3\times1,\qquad B_i:w_i\times1,
\qquad w_i\in\{5,19/4\}.
\tag{11}
\]

The source records dimensions and row membership, not a diagnosis or gap flag. For the proof only, write $b_i=4(5-w_i)\in\{0,1\}$. The source-to-question procedure uses exact width arithmetic. The independent checker instead reconstructs rectangle placements and computes their union and interior intersections by a coordinate sweep.

The target rectangle is $D=[0,8]\times[0,n]$. A renderer independently chooses order AB or BA in each row, placing the two tiles against opposite outer edges:

| Order | Placement of $A_i$ | Placement of $B_i$ |
|---|---|---|
| AB | $[0,3]\times[i,i+1]$ | $[8-w_i,8]\times[i,i+1]$ |
| BA | $[5,8]\times[i,i+1]$ | $[0,w_i]\times[i,i+1]$ |

The tiles are closed rectangles. Interiors of different tiles are disjoint; coincident boundary points are permitted. Orange paints $A_i$, blue paints $B_i$, and coincident painted boundaries use the same two-pigment superposition as wires. All sample centers at the two permitted pitches avoid tile boundaries.

The question asks whether these placements give disjoint-interior coverage of $D$, sufficient for the corresponding area-additivity warrant. Its answer is independent of row order:

\[
Q(w)=1\iff\bigcup_i(A_i\cup B_i)=D
\iff\forall i, 3+w_i=8.
\tag{12}
\]

**Proof.** Different open row bands have disjoint interiors. In one row, each tile is against an outer edge, and $3+w_i\le8$. If equality holds, their boundaries meet and their union spans the row. Otherwise the open interval between them has positive width $8-3-w_i=1/4$. Thus all rows cover exactly when all equalities hold. The uncovered area is

\[
\operatorname{area}\left(D\setminus\bigcup_i(A_i\cup B_i)\right)
=\sum_i(5-w_i)=\tfrac14\sum_i b_i.
\tag{13}
\]

Consequently, source dimensions, tile identities, row memberships, the target, every tile area, and the question remain fixed when the renderer exchanges AB and BA. This is a same-source layout change; it does not silently change tile widths. □

### 6.2 Discovered seam alignment is removable

For $n=2$ and $w=(5,5)$, orders (AB,AB) produce coarse rows

\[
A^3B^5,qquad A^3B^5.
\]

The adjacency scan finds one horizontal neighbor transition in each row. The corresponding vertical grid segments both have support coordinate $x=3$; their alignment is then generated by the common collinearity rule.

Changing only the second row order to BA produces

\[
A^3B^5,qquad B^5A^3.
\]

The seam coordinates are now 3 and 5. Their alignment disappears; the same four source tiles still partition the target. The fine-resolution control makes the same change with exactly the same source dimensions.

The claim concerns this specified pair of seams. With only the two possible seam coordinates and three or more rows, some pair must align; the construction does not claim that alternating orders removes all alignments at arbitrary $n$.

This alignment has no established inspection penalty. After coarse acquisition, either arrangement requires the same number of additional samples to verify coverage. From scratch with the independent row orders unknown, every all-good arrangement requires two samples per row (§7.2). Alignment is still reported as optional.

### 6.3 Coarse contact can hide a real gap

For either source width, midpoint sampling at pitch 1 gives

\[
\begin{array}{c|c}
\text{Order}&\text{Coarse row}\\\hline
AB&A^3B^5\\
BA&B^5A^3.
\end{array}
\tag{14}
\]

When $w_i=19/4$, the missed open gap is

\[
G_i=
\begin{cases}
(3,13/4)\times(i,i+1),&AB,\\
(19/4,5)\times(i,i+1),&BA.
\end{cases}
\tag{15}
\]

No coarse center has its $x$-coordinate in either interval. For fixed orders, all $2^n$ width choices therefore have identical complete coarse rasters. In particular, $w=(5,\ldots,5)$ and the source obtained by changing one width to $19/4$ have opposite answers and satisfy (8).

**Proposition 5.** No finite or unbounded sequence of permitted coarse inspections decides exact coverage on this class. The least exact cost is infinite.

This is stronger than a failure of one selected test. It is a complete-observation collision. The source-level counterexample to “adjacent unequal sampled colors imply complete coverage” is any row in (14) with width $19/4$. The rule fails even when its apparent seam is perfectly straight or aligned with another seam.

Every raster-derived count agrees on the valid and invalid cases, because the entire rasters agree. Counting adjacent transitions, intersections, alignments, or any combination of them cannot distinguish those sources.

The genuine gap causes the observational ambiguity. Seam alignment does not: changing AB to BA preserves the gap/no-gap aliases. The diagnosis and attribution do not conflate these two relations.

### 6.4 Fine relations can provide valid evidence

At pitch $1/4$, each source row is sampled by four pixel rows. Each of those rows has the following exact pattern:

| Order | Width $5$ | Width $19/4$ |
|---|---|---|
| AB | $A^{12}B^{20}$ | $A^{12}WB^{19}$ |
| BA | $B^{20}A^{12}$ | $B^{19}WA^{12}$ |

Here $W$ means a white sample, not a source label. The common zero-run scan locates the bracketed white interval without being told a seam or defect location. Its relation-answer set for the global question is $\{0\}$: it certifies failed coverage. Its acquired support has three pixels, but a white sample alone is already a negative certificate in this source class. The report records both costs.

Conversely, in the one-row source class, a horizontal adjacent orange/blue pair at the refined seam has relation-answer set $\{1\}$. The only legal failed source of that order necessarily puts a white sample between the two pigments, and the opposite order does not produce that adjacency at the asserted coordinate. This is a derived contact warrant under the fine sampling and width convention. At coarse resolution the apparently analogous relation has answer set $\{0,1\}$.

For more rows, a local positive contact can certify a row fact without certifying the global conjunction; a negative row fact suffices to refute global coverage. The full possibility sets prevent the procedure from making that quantifier error.

## 7. Tight area inspection bounds

### 7.1 After a charged coarse scan

The full coarse scan costs $8n$ samples. Its color transitions reveal each order, although they reveal none of the width choices. The synthesized refinement strategy can then inspect

\[
u_i=
\begin{cases}
(25/8, i+1/8),&AB,\\
(39/8, i+1/8),&BA.
\end{cases}
\tag{16}
\]

These are permitted fine centers. The renderer gives blue at $u_i$ exactly when $w_i=5$, and white exactly when $w_i=19/4$. Reject on a white value; accept after every row has returned blue.

The implementation does not receive (16) as a site list. For the fresh coarse observation it filters the legal fine cases by their matching coarse rasters, then runs the same minimum-cost procedure on that remaining set. The emitted tree queries the corresponding gap-sensitive coordinates. Formula (16) is a proof of the resulting uniform strategy for every $n$.

**Proposition 6.** The exact additional worst-case cost, after the complete coarse raster is acquired and retained, is $n$.

**Proof.** Equation (16) gives the upper bound. On an all-good source, if a strategy never acquires a new sample in $G_j$, replacing $w_j=5$ with $19/4$ changes none of its observations. That substitution changes the required answer. Each sample lies in at most one of the independent open row gaps. At least $n$ new samples are therefore necessary. □

The complete workflow uses $9n$ samples and reaches pitch $1/4$. The coarse and fine centers are **not nested sample sets**. The old $8n$ values are retained; $n$ new values are acquired at different physical coordinates. Samples already cached are not charged twice.

### 7.2 From scratch with unknown orders

**Proposition 7.** With pitch $1/4$ available and independent row orders unknown, the exact worst-case coverage cost is $2n$. Every all-good transcript needs at least two samples per row.

**Upper bound.** In each row inspect both candidate gap centers, $25/8$ and $39/8$, at height $i+1/8$. A failed AB row returns white at the first; a failed BA row returns white at the second. Both are blue on every good row. Reject on any white; otherwise accept after $2n$ samples.

**Lower bound.** In a fixed row there are four possible source/layout states: good AB, failed AB, good BA, failed BA. Every fine sample belongs to one of these classes:

- At $x<3$ or $x>5$, its color may reveal order but is independent of width.
- In $(3,13/4)$, it tests the AB gap. Every good source and a failed BA source return blue there.
- In $(19/4,5)$, it tests the BA gap. Every good source and a failed AB source return blue there.
- At all remaining permitted centers it is constant across the relevant unresolved width alternatives.

No first sample, on an all-good source, rules out failure in that row. A first orientation sample leaves the width uncertain; a first gap sample leaves a failed source of the other order possible. Different rows vary independently. If some row has fewer than two samples, its unresolved failure can be substituted while all observations in the other rows are held fixed. Thus every all-good acceptance needs at least $2n$ samples. The upper bound is tight. □

This lower bound remains valid if coarse samples are also available as unit-cost queries: they can reveal order but cannot reveal width. It does not assume that every failed input requires $2n$; a discovered white sample can terminate rejection earlier.

## 8. Controlled attribution and repair discovery

### 8.1 Fixed and changed quantities

The executed intervention experiment fixes:

- the exact source tiles, dimensions, identities, row memberships, and target;
- the coverage question and acceptance requirement;
- the pigment palette, grid origin, and unit point-sample cost;
- all original possibilities for unknown independent row orders.

Its permitted changes are: independently exchange AB and BA in selected rows using a **source-independent** bit mask, and choose one of the two public sampling pitches. A mask is fixed independently of actual widths; it cannot encode an answer through a source-dependent choice.

For $n=2$, the replay evaluates all $2^2\cdot2=8$ mask/mode choices. Each changed drawing is regenerated from the same source with the altered order. The same ambiguity test and minimum-cost procedure run on every candidate. All four coarse choices remain impossible. All four fine choices have exact cost 4. Selection is computed from these results, minimizing inspection cost and then required precision; it is not a supplied “gap repair” entry.

The larger uniform claim follows directly: source-independent flips permute the allowed order vectors, so they cannot remove a gap/no-gap collision at coarse pitch. Refinement supplies the distinguishing observations and has the $2n$ optimum already proved. The algorithm is complete among this intervention menu, not among every imaginable encoding.

If a renderer deliberately chooses AB to mean good and BA to mean failed, it has introduced a different encoding convention. Such a source-dependent layout policy could communicate the answer through order. That possibility does not contradict the coarse lower bound, whose convention permits both orders for every source. Adopting the new policy requires rebuilding the possibility set and explicitly accounting for the source information used to choose it.

### 8.2 Why the changed relation accounts for the improvement

For a fixed order, compare a good source and one with only row $i$ shortened. At every permitted sample center, the two color fields agree outside $G_i$ from (15). Their colors can also differ at rectangle boundaries, but none of those boundaries is a permitted sample center. Every coarse sample misses the open gap. A successful refinement must acquire a permitted sample in that previously missed interval; a permitted sample elsewhere cannot separate those two sources.

The added decoder uses exactly the newly available zero/nonzero values there, together with the already acquired coarse color order in the conditional protocol. Its decision factors through those values. In the refined image, the bounded zero run supplies an inspectable separation relation; its derived answer set is $\{0\}$. Thus the improvement is attributed to acquisition resolving the separation, with the lower bound applying to all permitted old inspections.

The physical tiles and their mathematical gap are unchanged by the precision intervention. What changes is whether the observation records an empty interval rather than only neighboring differently colored samples. Refinement does not repair an actually failed partition into a valid partition; it repairs the reader's inability to decide which source was supplied.

The row-order controls alter several painted regions together. No claim is made that changing a single boundary pixel faithfully implements an entire legal layout change. The report states which tiles move together.

### 8.3 No repair by processing indistinguishable pixels

**Proposition 8.** If two sources have the same acquired raster $z$, every deterministic transformation $F(z)$ has the same output on both sources. Therefore it cannot distinguish their opposite required answers.

**Proof.** Equal inputs to a function have equal outputs. Applied at every stage, the statement also covers adaptive processing with no new observations. □

Enlargement, interpolation, contrast changes, geometric annotation, or an added label computed solely from the coarse bitmap cannot fix the gap ambiguity. Randomized processing has the same output distribution on the identical inputs and cannot give an exact distinguishing answer either.

The fine acquisition assumes access to the original physical color field. The executable replay simulates that acquisition using its source-backed renderer; it does not claim to extract fine detail from a coarse PNG. If only the coarse PNG survives, obtaining the new detail requires the original source, a new measurement, or another information channel.

One explicit alternative interface allows one intrinsic tile-width record per query. Then all-good acceptance needs $n$ width-record reads by the same independent-row substitution argument. Those are separate source-access operations, not image inspections; any new displayed marks or samples must also be charged. An unrestricted oracle returning the final answer would be a different interface and is not covered by this $n$-record bound.

### 8.4 Resource ledger

| Operation | Resource charged | Information available afterward |
|---|---|---|
| Full wire scan | $580n$ palette samples at pitch 1 | Entire wire raster; all locations can be searched offline |
| Uniform matching read from scratch | $n$ palette samples at pitch 1 | Matching vector |
| Uniform complete-history read from scratch | Worst case $2n$ palette samples at pitch 1 | All event bits |
| Full coarse area scan | $8n$ palette samples at pitch 1 | Row order, but no width distinction |
| Full fine area scan for an illustration | $128n$ palette samples at pitch $1/4$ | Entire fine raster |
| Optimal fine coverage read from scratch | Worst case $2n$ samples at pitch $1/4$ | Coverage answer |
| Fine read after retained coarse scan | $n$ additional samples; $9n$ total | Coverage answer |
| Optional source-record interface | $n$ width-record reads in the all-good case | Exact widths, unavailable from coarse image alone |

Source enumeration, decoding computation, and rendering are excluded from these inspection counts; §4.5 gives the finite computation bounds. The examples introduce no extra visible annotation channel into the audited rasters. Captions and highlighted coordinates in this report are explanatory audit material; treating them as reader input would change the resource model.

## 9. Fresh inputs, located evidence, and independent checks

### 9.1 Fresh wire history

The fresh input is

\[
((1,1),(0,1),(1,0)).
\]

Its renderer produces a $29\times60$ raster. The generic pigment-intersection scan returns precisely the sample-index coordinates

\[
(8,8),\ (20,8),\ (20,28),\ (8,48).
\]

Their physical centers follow (1). The independently read endpoint colors at $(28,4),(28,24),(28,44)$ are orange, blue, blue, establishing matching vector $(0,1,1)$. The intersection predicates establish the respective event coordinates of history $(1,1,0,1,1,0)$, rather than incorrectly asserting that one intersection determines the whole vector.

### 9.2 Fresh area pair

Take orders $(\mathrm{AB},\mathrm{BA},\mathrm{AB})$. Compare widths

\[
w^+=(5,5,5),\qquad w^-=(5,19/4,5).
\]

The entire coarse raster is identical for the two sources. Its three rows are $A^3B^5$, $B^5A^3$, and $A^3B^5$. The total tile areas are respectively (24) and $95/4$. The failed source leaves

\[
(19/4,5)\times(1,2)
\]

uncovered, with area $1/4$.

In the fine raster the generic separation scan finds the white sample at index $(19,4)$, physical center

\[
(39/8,9/8).
\]

Its horizontal bracket samples have indices $(18,4)$ and $(20,4)$. They are blue and orange, so the located relation is blue–white–orange. The corresponding sample in the valid source is blue. The relation itself warrants failed coverage; the middle white sample alone is the minimum negative certificate within that support.

Filtering the fine source possibilities by the fresh coarse image leaves eight width choices with the observed orders. The same synthesized minimum-cost reader uses at most three new fine samples. The complete retained-coarse protocol is therefore $24+3=27$ samples at finest pitch $1/4$. Its actual rejection path on the displayed failed input can be shorter; the quoted cost is the worst case over the eight still-possible sources.

### 9.3 Replay and verification

From the extracted bundle directory run:

```bash
python3 replay.py --out output
python3 check_independent.py output/report.json
python3 -m unittest discover -v
```

The mathematical replay and independent checker use Python's standard library. The already supplied overview figure can optionally be rebuilt with `python3 make_figures.py`; that illustration script uses Pillow. PNG exports from the replay itself require no imaging package.

`output/index.html` displays the exact rasters and links to their complete discovered-relation reports. `output/report.json` records every legal case, optimal reader, located certificate, ambiguity pair, optional change, and intervention result. Fresh input JSON is in `output/inputs/` and copied into `inputs/` in the delivered bundle.

The independent checker imports neither `model.py` nor `engine.py`. It:

- reconstructs wire pixels from linear segment anchors and area pixels from exact rational rectangle membership;
- checks rectangle union and disjoint interiors by an independent coordinate sweep;
- verifies complete enumeration of each source/layout slice;
- executes every branch of the emitted reader on every compatible legal case;
- proves the finite one-panel properties used in the product lower bounds and independently searches depth-bounded decision trees for $n\le2$;
- regenerates the geometric grammar and checks every exported relation's support, relation-answer set, support-answer set, partial facts, and minimum support certificate;
- decodes each PNG and checks its scaled RGB values against the independently reconstructed raster;
- checks equal-score pairs, every repair action, and the conditional refinement possibilities.

The executed artifact has **12 experiments, 336 legal cases, 15 PNG/raster pairs, 7,988 relation analyses, 6 selected located witnesses, 3 optionality controls, and 8 tested repair actions**. The independently reconstructed costs for $n=1,2,3$ are respectively $n,2n,\infty,2n$ in the order of the first four rows of §1.

Four separate temporary corruptions were rejected: a changed raster cell, an incorrect relation-answer set, an incorrect minimum cost, and a changed support index. These checks establish that the verifier does not merely print the producer's claimed results. They do not replace the universal proofs.

## 10. Relation to the supplied prior constructions

The distinctions below follow from the referenced files at the specified commits, which were read for this resolution.

| Prior construction | Supplied structure relevant here | Added by this resolution |
|---|---|---|
| [Q52 minimum-burden policies](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/archive/docs/research/addressed/Q52.md) | Synchronous encodings, a declared set of conspicuous symbols, inspection budget, and certificate-based charges | Positions and geometric relations are first generated from finished sampled colors; optionality, partial warrants, and operational loss are checked separately |
| [Rendered comparisons](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/tools/rendered_quality/README.md) | Supported SVG syntax and bindings naming edges, nodes, or tile roles, with role-specific reader tests | No source-to-SVG identifiers or selected roles enter the discovery engine; the same sampled-color predicates process wires and rectangles |
| [Q126 replay](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/4b24eb2/docs/research/responses/pending/Q126-replay.zip), especially its resolution §3.3 | Exact vertex-coordinate inspection and a synthesized arithmetic reader; raster illustrations do not establish exact zero judgments | A physically specified finite sampling model, source collisions at that resolution, and charged recovery through newly acquired measurements |
| [Whole-family comparison limits](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5a9bb1d/archive/docs/research/addressed/visual-cue-comparison.md) | A boundary for universal comparisons of succinct unbounded rendering families | A uniform construction for explicit finite slices, plus proofs over their unbounded union; no unrestricted universal renderer-comparison decision is claimed |

The finite inverse-rendering step is deliberately more expensive than a domain-specific detector. Its role is to derive and check the missing cue semantics, including counterexamples and resource effects, without a supplied semantic cue table.

## 11. Exact scope and limitations

### 11.1 Relationships the procedure can miss

The implemented geometric language can miss long zero runs beyond its support bound, curved-boundary properties, global connectivity, enclosed-region topology, numerical ratios, metric or angular relationships, long-range patterns requiring more than four boundary samples, textual labels, other color channels, and relations expressed only in another geometric language. It also cannot recover subpixel information not recorded by its physical observation model.

Some broader properties could be computed from the raster with a larger grammar. That is a different completeness claim. The code reports all relations in its actual grammar rather than implying it has discovered every meaningful relationship.

### 11.2 Source promises are essential to the positive witnesses

The positive area warrant depends on the exact width alphabet in (11). If arbitrary rational widths are allowed, replace $19/4$ by $5-1/16$ in an AB row. The true gap $(3,3+1/16)$ misses every pitch-$1/4$ sample, so the good and failed fine rasters agree. More generally, with no positive lower bound on feature size, a finite fixed grid cannot establish exact coverage from absence of sampled white points.

Likewise, a purple sample in an unrestricted artwork need not be a history event. The event interpretation follows from (10) and the history convention. A different reader convention requires recomputing the source alternatives and warrants.

The public slice matters. If $n$ is only an analyst's cutoff and larger compatible sources remain possible to the reader, the finite implication test is not justified. Here calibrated canvas dimensions and the stated source convention fix $n$ independently of the answer.

### 11.3 Effectivity alone is insufficient for arbitrary global discovery

A self-contained obstruction explains why the theorem is scoped. Given an arbitrary program $M$, let sources be natural numbers $t$, all rendering the same one-pixel image. Define the computable question

\[
q_M(t)=1\iff M\text{ has not halted in its first }t\text{ steps}.
\]

The image warrants answer 1 over every source exactly when $M$ never halts. A total algorithm deciding all such global warrants would decide nonhalting and hence halting. The latter is impossible: if a halting decider existed, the program that loops precisely when that decider says it halts on its own input would contradict the decider on its own code. Thus unrestricted effective specifications cannot have the terminating completeness promised for our reader-known finite slices.

This obstruction is not used to leave any selected case unresolved. The chosen class has explicit finite slices, and Theorem 2 covers each of them uniformly.

### 11.4 What the resource results do and do not support

The results concern exact point-sample acquisition, fixed precision capabilities, and free computation. They do not measure human search time, attention, confusion, aesthetic preference, sensor energy, printing cost, or practical implementation complexity. No such empirical claims are made.

The repair search is complete among the declared legal flips and sampling modes. It does not optimize arbitrary labels, source-dependent coding policies, palettes, or invented sensor operations. Adding one of those changes the convention or information resources and requires another stated comparison.

## 12. Disposition of every request

| Requirement in Q129 | Resolution |
|---|---|
| Effective class with unbounded instances | Sources and renderers in §§2, 5.1, 6.1; uniform theorem §4 |
| Reader knowledge and common physical observations | §2.2, with fixed grid phase, palette, acquisition charge, and separate precision resource |
| No supplied salient sites, cue meanings, or defect tests | Raster-only grammar §3.1; separate source inversion §§3.3–4.3; engine has no medium dispatcher |
| Derive relations and locate their evidence | Equations $3$–$7$, emitted supports, and fresh coordinates §9 |
| Removable incidental relation | Same-source double-crossing and seam-alignment controls §§5.3, 6.2 |
| Loss of required witness or distinction | Complete coarse source collision and impossibility §6.3 |
| Relation that supplies a valid witness | History event, fine empty interval, and fine one-row contact §§5.2–5.3, 6.4 |
| Source-level counterexamples | Histories 10/11 for a local matching inference; exact shortened rectangle for apparent coarse contact §§5.3, 6.3 |
| Report optionality without invented penalty | Exact equal matching costs and area alignment result §§5.4, 6.2 |
| Controlled change with fixed facts | §8.1 and same-source optionality records |
| Lower bound before and decoder afterward | Coarse impossibility; tight $2n$ fine and $n$ conditional bounds §§6.3–7 |
| Attribution to the observed relation or interacting changes | Gap-support difference argument §8.2; paired tile movements explicitly stated |
| Acquisition, marks/channels, resolution, and inspection charged | §§2.2, 7, 8.3–8.4 |
| Processing indistinguishable images cannot help | Proposition 8 |
| Same discovery principle in two materially different media | One engine for digital wire paths and wire-free rectangular fields |
| Equal coincidence scores with different effects | Three executed equal-score controls §§5.3, 6.3, 9.3 |
| Fresh inputs, outputs, located witnesses, independent checks | §9 and the complete replay bundle |
| Relationships missed and conclusions supported by bounds | §11 |

Every requested obligation is met for the stated class and observation contract. The limitations above delimit the theorem; no unresolved case within that contract is deferred.
