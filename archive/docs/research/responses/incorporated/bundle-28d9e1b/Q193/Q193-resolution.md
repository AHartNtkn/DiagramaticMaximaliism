# Q193 — Derive an organization that makes a native relationship inspectable

## Disposition

The request is resolved as a constructive mathematical and instrument result. The construction below derives a visual organization from a native system of ratio constraints, produces the figure without selecting a violating comparison, locates evidence by scanning the actual exported raster, and verifies that evidence in the original rational data. It also derives a larger pattern from an independently defined source model, supplies meaning-preserving organization controls, charges preparation and observation, and identifies when an ordinary computation is preferable.

The proved capability belongs to the specified raster reader. No experiment with human participants was conducted, and no claim of human perceptual advantage or subsequent learning is made. The brief explicitly permits a formal observer result. The logical arguments below establish the general statements; `q193.py` supplies executable checks and all figures. The replay results are in `generated/Q193-verification.json`.

**Constructive principle.** Derive alternative calculations of the same named quantity from the native equations. Realize their composition by calibrated spatial operations, and use the equality of their target names to determine which endpoints must share a reference. Preserve the native premises needed to check a located discrepancy. Choose this figure only when its complete spatial field serves the intended use better than a decision, a short witness, or a numerical summary.

This is not a universal claim that every subject has a useful planar depiction. Its precise native scope and its failures are stated below.

## 1. What is supplied, and what is withheld

### 1.1 The general ratio brief

The input is a finite directed multigraph with named vertices. An edge record

\[
e:u\longrightarrow v
\]

has a positive rational label \(r_e\), interpreted as the exact assertion

\[
w_v=r_e w_u. \tag{1}
\]

Traversing that record backward uses \(r_e^{-1}\); this does not assert that a second independent measurement was supplied. A closed traversal is a sequence of incident edge traversals returning to its starting vertex, with a sign \(\sigma=+1\) for following a stored direction and \(-1\) for reversing it. Its product is \(\prod r_e^{\sigma}\). The task is to determine whether positive weights can satisfy every record and, on failure, to identify a closed traversal whose product differs from one. A second permissible use is to inspect the distribution of disagreements against a declared reference calculation.

The native brief does not specify a page layout, an alignment, a witness, a conclusion, or an operation called “see an incompatible cycle.” In the ratio-only version, it supplies no unreported scores or latent weights.

### 1.2 A separate native source for the worked figure

The worked source is synthetic and exactly specified. It is not a record of observations on people. Let the names \(A,\ldots,L\) correspond to \(i=0,\ldots,11\), and define

\[
s_i=17i\bmod 41,
\qquad
Q(a)=\left\lfloor\frac{a+3}{7}\right\rfloor,
\qquad
r_{ij}=2^{Q(s_j-s_i)}\quad(i<j). \tag{2}
\]

Here \(Q(a)\) is nearest-integer rounding of \(a/7\). Integer numerators divided by seven cannot produce a rounding tie. Every unordered pair supplies one exact rational report, so there are \(\binom{12}{2}=66\) records.

This native source includes the scores and the generation rule as well as the reports. It contains no coordinates, color assignments, reference tree, chosen cycle, or selected exception. The function `native_source` accepts no layout, witness, discrepancy, or rejection-sampling argument. This establishes independence of the definitions of source and drawing. It does not claim historical preregistration.

The two native access contracts remain separate:

| Available native input | Permitted ordering |
|---|---|
| Graph and rational reports only | Name order; the reference construction uses only those reports |
| The full source in (2), including scores | An order derived from the source rounding remainders |

The deliverable includes both figures. The ratio-only algorithm never needs the scores.

### 1.3 What the first reader receives

The reader receives the broad exact-consistency question, the completed figure, and these conventions:

- Row \(i\), column \(j\) denotes the report \(w_j/w_i=r_{ij}\).
- A signed horizontal arrow length of eight pixels denotes one unit of \(\log_2 r_{ij}\). Right is positive and left is negative. A length-zero arrow denotes ratio one.
- The printed fraction gives the exact native value. The open small circle is the start; the purple disk is the end. Every terminal disk uses the same pigment.
- A teal reference segment marks the target coordinate obtained through the name-selected reference tree.
- The registered view places starts using the source references. The translated control explicitly withdraws that placement convention.
- Reverse-direction cells denote reciprocal copies of the supplied reports.

No failing location, answer, or distinguished cycle is supplied. The ordinary conventions identify the meanings of coordinates and marks; they do not return a consistency predicate. Withholding the arrangement concerns the **starting native brief**. The completed arrangement is necessarily visible when the reader views the figure.

The standalone gallery opens without a selected cell or an expanded answer. Selecting any cell retrieves its native premises; a separate action multiplies them exactly. This is a reviewable implementation of the information contract, not evidence from a human experiment.

## 2. The native equations derive the arrangement

### 2.1 Remove the free choice of root scale

Ignore edge directions when determining reachability. Let \(c\) be the number of equivalence classes of vertices under undirected reachability. Choose a spanning forest \(T\) using graph incidence and name order only. The program uses breadth-first search, with roots and neighbors ordered by their native IDs; no ratio comparison influences membership in \(T\).

Set \(W_a=1\) at the selected root \(a\) of each class. Propagate the labels along forest edges, using reciprocals for backward traversals. This gives a positive rational candidate \(W_v\) for every vertex. These are provisional values satisfying the forest equations; they are not asserted to explain all reports.

For each report define the alternative endpoint value and the reference endpoint value

\[
P_e=W_u r_e,
\qquad R_e=W_v. \tag{3}
\]

Both calculations refer to the **same native quantity \(v\)**. That identity supplies the reason to compare their positions and the reason to group by target name.

### Theorem 1: complete reference test and native witness

The following are equivalent:

1. Positive real weights satisfy every report.
2. The rational candidates \(W\) satisfy every report.
3. \(P_e=R_e\) for every edge outside \(T\).
4. Every closed edge traversal has signed product one, allowing reverse traversal with inverted labels.

If \(P_e\ne R_e\), the edge \(u\to v\) followed by the unique forest path \(v\leadsto u\) has product

\[
\frac{W_u r_e}{W_v}\ne1. \tag{4}
\]

**Proof.** If true weights exist, propagation along a forest path gives \(W_v=w_v/w_a\). Hence (3) agrees on every edge. Conversely, agreement on the nonforest edges, together with the already satisfied forest edges, makes \(W\) a solution. Products of genuine weight ratios telescope to one around any closed traversal, regardless of which stored directions it reverses. For a nonforest edge, the forest path back has product \(W_u/W_v\), giving (4). Thus a nonzero test produces a native contradiction and the closed-traversal condition implies every test agrees. This also covers self-loops and parallel records: their fundamental cycles may have one or two edges. ∎

There are exactly \(m-n+c\) nonforest tests. The construction therefore does not enumerate all cycles. On the complete worked graph, the ID-chosen forest is the star rooted at \(A\); every nonforest certificate uses three reports.

### 2.2 Derive spatial composition rather than supply a visual predicate

Seek a strictly increasing scalar coordinate \(\phi\) for positive ratios in which native multiplication can be drawn by translation:

\[
\phi(ab)=\phi(a)+\phi(b). \tag{5}
\]

These two requirements force

\[
\phi(r)=C\log_2 r,\qquad C>0. \tag{6}
\]

**Proof.** Put \(C=\phi(2)>0\). For each positive integer \(N\), select the integer \(k_N\) with \(2^{k_N}\le r^N<2^{k_N+1}\). Monotonicity and (5) give

\[
Ck_N/N\le\phi(r)<C(k_N+1)/N.
\]

Both bounds converge to \(C\log_2 r\). ∎

Thus logarithmic length is derived from an explicit compositional and order-preserving design requirement. It is not asserted to be the only possible visual convention if those requirements are removed.

For dyadic reports \(r_{ij}=2^{k_{ij}}\), the relevant coordinates are exact integers. Write \(q_i=\log_2W_i\). In the cell for \(i\to j\), let \(x_j\) be the physical reference coordinate for that target and let \(S\) be the pixel spacing per exponent unit. Draw

\[
\begin{aligned}
\operatorname{tail}_{ij}&=x_j+S(q_i-q_j),\\
\operatorname{head}_{ij}&=\operatorname{tail}_{ij}+Sk_{ij}.
\end{aligned} \tag{7}
\]

The signed length is exactly \(Sk_{ij}\), preserving the meaning of the native ratio vector. The subtraction of \(q_j\) merely chooses the local origin for the target column. It does not test whether the report agrees.

The native constraint becomes

\[
q_i+k_{ij}=q_j
\quad\Longleftrightarrow\quad
\operatorname{head}_{ij}=x_j. \tag{8}
\]

Consequently, if one weight per name explains every report, **all terminal marks in each target column lie on its reference**. The drawing places all reports by the same formula. It neither colors a detected violation nor chooses a cycle in advance.

The grouping and alignment were absent from the native specification. They have now been derived: multiplication determines addition of lengths; the forest determines provisional source positions; equality of the target names determines a common reference; the equations determine endpoint alignment.

## 3. Deriving a whole-pattern ordering from the source model

The ID-ordered view already permits discovery of a violating cycle. The richer source in (2) supports a further arrangement that makes its repeated structure inspectable together.

For the \(A\)-star,

\[
q_i=Q(s_i),\qquad t_i=s_i-7q_i.
\]

Nearest-integer rounding commutes with integer translation, so

\[
\begin{aligned}
k_{ij}
&=Q(s_j-s_i)\\
&=q_j-q_i+Q(t_j-t_i),\\
d_{ij}:=q_i+k_{ij}-q_j
&=Q(t_j-t_i). \tag{9}
\end{aligned}
\]

The equation says which native source attribute controls the terminal positions. It therefore gives a reason to sort names by \(t_i\), breaking ties by ID, before deciding which entries deserve attention. This ordering uses an individual source attribute. It does not evaluate the consistency of each edge, search for a witness, color exceptions, or discard agreeing entries.

For this source:

| Names | Remainder \(t_i\) |
|---|---:|
| C, E, G, I, K | \(-1\) |
| A | \(0\) |
| H, J, L | \(2\) |
| B, D, F | \(3\) |

The resulting row and column order is

\[
C,E,G,I,K,\ A,\ H,J,L,\ B,D,F.
\]

This calculation illustrates the design principle at two levels: the ratio equations derive registration; the independently supplied generation rule derives an order that groups repeated endpoint behavior.

The sorting would be unjustified additional information in a report-only brief. The ID-ordered companion deliberately demonstrates the construction without it. The symbolic baseline receives the same scores whenever the figure uses them; it may derive (9) and summarize the groups directly.

## 4. The produced figure and the result it makes available

![All reports drawn with uniform vectors in the source-derived order](generated/Q193-registered.png)

The source-derived figure, its ID-ordered companion, and the translated control are also embedded in `generated/Q193-gallery.html`. The image is 1460 by 1144 pixels. The numerical guarantees below refer to those original pixels, not an arbitrary rescaled chat preview.

The exact source and reference arrays are

\[
\begin{aligned}
s&=(0,17,34,10,27,3,20,37,13,30,6,23),\\
q&=(0,2,5,1,4,0,3,5,2,4,1,3),\\
t&=(0,3,-1,3,-1,3,-1,2,-1,2,-1,2).
\end{aligned}
\]

Only the difference between remainders \(-1\) and \(3\) has magnitude at least four. By (9), exactly the pairs between

\[
U=\{B,D,F\},\qquad V=\{C,E,G,I,K\}
\]

have nonzero displacement. Their support is the complete bipartite graph \(K_{3,5}\): fifteen stored comparisons. The oriented figure displays each supplied report and its reciprocal, hence thirty displaced terminal marks. This is the complete field of **disagreements against the A-star**, not a claim that fifteen particular reports are erroneous.

Among the 55 nonforest records, the signed displacements are:

| Exponent displacement | Number |
|---|---:|
| \(-1\) | 12 |
| \(0\) | 40 |
| \(+1\) | 3 |

The eleven forest reports have displacement zero. The total is 66.

An exact certificate, after its location has been found, is

\[
r_{AB}=4,\qquad r_{BC}=4,\qquad r_{AC}=32,
\]

so

\[
r_{AB}r_{BC}r_{CA}=4\cdot4\cdot\frac1{32}=\frac12\ne1. \tag{10}
\]

All three labels remain available in the native file and in the interactive evidence panel. Equation (10) proves the failure of the exact common-weight explanation without requiring trust in perceived alignment.

## 5. Discovery by a specified observer

### 5.1 Available measurements and independent justification

The implemented observer is a digital raster instrument. Its input is the exported PNG, the public rectangular cell geometry, the row/column name list, and two calibrated pigment values. It is not given ratios, scores, forest weights, cycle products, predicted displacements, or a list of failing cells.

Its elementary acquisition is an RGB read at one integer pixel address. This operation is defined by the image format, independently of the ratio question. The algorithm traverses the entire raster. Within each public cell, it collects pixels with the terminal pigment and pixels with the reference pigment, then computes each mark's horizontal center from the extrema of its colored pixel coordinates. The two marker roles are drawn so that their colored pixels remain available when their horizontal coordinates agree.

All endpoints have the same purple pigment. The pigment is a mark-role convention, never a Boolean answer. The reference pigment is the same in every cell. Reading those colors cannot reveal whether a comparison agrees until the coordinates have been measured and compared.

The instrument tests whether the measured horizontal difference exceeds four pixels in absolute value. This is a general geometric comparison. It has no multiplication or cycle predicate as an elementary operation.

The PNG reader uses exact RGB equality. It models an ideal digital channel and does **not** implement optical color calibration, noise-tolerant segmentation, or invariance under resampling. The positional robustness theorem below is conditional on obtaining centers to the stated accuracy; it does not turn this exact-color implementation into a tested camera model.

### 5.2 Separation theorem

Suppose the two measured centers each have error at most \(\eta\) pixels. A true zero displacement gives measured difference at most \(2\eta\). A nonzero integer displacement has physical magnitude at least \(S\), so its measured magnitude is at least \(S-2\eta\). Therefore any threshold \(\tau\) satisfying

\[
2\eta<\tau<S-2\eta \tag{11}
\]

gives an exact locator for the dyadic class. Such a threshold exists when \(S>4\eta\).

The provided drawing uses \(S=8\). With \(\eta\le1\), threshold four separates the possible magnitudes: agreement is measured at most two pixels away, and disagreement at least six. The ideal PNG centers are recovered exactly. The executable also checks all 63 combinations of integer displacements \(-3,\ldots,3\) and individual localization errors \(-1,0,1\); that finite check supplements, rather than replaces, the proof for all integer displacements and all real errors in the interval.

The gap here is not an assumed feature of a conveniently chosen bad report. All dyadic reports have integer logarithmic coordinates; a nonzero fundamental-cycle exponent is necessarily an integer of magnitude at least one.

### 5.3 What is found, and what is verified afterward

The raster observer measures all cells and returns their physical displacements and addresses. It detects thirty oriented off-reference marks, denoting fifteen distinct supplied comparisons. Both registered orderings give exactly the same set after names are decoded.

For a selected cell, the native verifier then retrieves that report and its forest path and multiplies their rational labels. The selected comparison \(BC\) produces (10). This arithmetic is subsequent verification; it is not hidden in pixel acquisition.

Recovering the larger pattern also has an explicit step. Construct the graph whose edges are the **measured** disagreeing pairs. Breadth-first traversal assigns a bipartition; checking that each degree equals the size of the opposite side verifies completeness. The delivered code performs this calculation on the measured set, not on its independently computed test oracle. The nonisolated vertex sets are exactly \(U,V\), of sizes three and five, and all fifteen cross-pairs are present. This takes \(O(n+m)\) graph operations after the measurements. Recognition of \(K_{3,5}\) is not treated as one visual primitive.

### 5.4 The actual observation bill

One raster acquisition inspects

\[
1460\cdot1144=1,670,240
\]

pixels. The implementation pays that work for each displayed view, including blank areas and labels; it does not claim an optimized sampling schedule. Marker extraction and extrema reduction take linear work in the raster size. Cell coordinates and the name list locate a native report without searching a second unindexed list. An unindexed list would incur its search cost.

Parallel image acquisition would change latency and hardware requirements, not eliminate the number of acquired samples or the reduction over them. The symbolic baseline may use the same hardware parallelism.

The formal result is exact recovery of a conflicting native cycle and, after the stated graph calculation, the full reference-relative support pattern. No measured human noticing probability, discovery time, or learning effect is reported because none was observed.

## 6. What changing the organization does

### 6.1 A control that preserves local evidence

Switching from the source-derived order to alphabetical name order moves complete correctly registered cells. It leaves (7) intact. Accordingly, both rasters yield the same fifteen native pairs. The compact rectangular organization of the two remainder classes disappears, while local alignment remains a valid test.

This control distinguishes the additional organization of a repeated pattern from the registration needed to locate a single contradiction. It would be false to claim that every reordering destroys discovery.

### 6.2 A control that removes the essential registration

The translated control applies an ID-dependent horizontal translation of \(+8\) or \(-8\) pixels independently to every report arrow and its printed ratio label. The translation is selected by a fixed function of the two IDs, not of the report value or the outcome. It preserves each native ratio's signed vector length, direction, exact label, and source/target identity. It does not move the target reference segment.

![The same native ratio vectors after independent translations](generated/Q193-translated.png)

This is a valid depiction of the same ratio vectors under the explicitly stated unregistered convention. It is **not** claimed to be another valid use of the registered-start convention. Keeping that original coordinate interpretation after moving the arrows would be a false depiction.

The geometric test now yields 117 apparent disagreements among oriented cells, whereas the exact native data are unchanged. More decisively, the replay constructs an entirely consistent report table from the forest weights and applies the same translations: every one of its 132 oriented cells appears off-reference. This proves that endpoint-to-reference displacement ceases to certify a native contradiction when the start-registration premise is removed.

The raw mathematical information remains available. A reader can recover it by reading the exact labels and joining records by names, or by restoring the placement rule (7). Both are workable. No asymptotic penalty for the translated view is asserted: an indexed symbolic reader can still process it in linear numbers of report operations.

This ablation does not move a point on a fixed scalar axis and falsely claim its encoded scalar is unchanged. The preserved token semantics are the **signed ratio-vector length, direction, and exact report label**. Absolute placement is the relational information under test.

## 7. The cost comparison and resulting design decision

### 7.1 Charge the construction

Let \(n\) be the number of names, \(m\) the number of records, and \(B\) an upper bound on the bit length of an input numerator or denominator. Each forest path has at most \(n-1\) edges, so its unreduced rational products have \(O(nB)\)-bit numerators and denominators. There is no need to assume that multiplication of arbitrary rationals costs one machine instruction.

After deterministic ordering of the input adjacency lists, forest construction takes \(O(n+m)\) graph operations. Sorting arbitrary supplied IDs can cost \(O((n+m)\log(n+m))\) comparisons and is charged if needed. Propagating unreduced integer products and checking every remaining edge takes \(O(n+m)\) multiplications and comparisons of \(O(nB)\)-bit integers. With school multiplication, a conservative bit-operation bound is

\[
O((n+m)(nB)^2)
\]

in addition to input ordering and reading. This bound describes an implementation that need not reduce fractions. The executable uses Python's exact `Fraction`, including its own reduction costs; its claims of correctness do not depend on treating those costs as free. Its `solve` helper also reconstructs and multiplies the full forest cycle for every failed comparison: for f failures this adds O(fn) graph operations and up to fn rational multiplications, plus the certificate output. That is additional all-witness validation work, not the cost of the decision-only baseline or the renderer; the renderer calls `forest` directly.

For already recognized dyadic input with exponents bounded by \(K\), the forest uses integer additions, and potential magnitudes are at most \((n-1)K\). The arithmetic bit length is \(O(\log(nK))\). Recognition/extraction of dyadic exponents from printed rational integers still reads their bits. The source-specific remainder order adds a sort of \(n\) values and the arithmetic deriving those values.

Drawing all native vectors and labels adds their output length, coordinate calculations, and pixel generation. A complete directed atlas uses \(n(n-1)\) displayed arrows for the \(\binom n2\) independent reports. This reciprocal duplication is a deliberate output cost. For sparse graphs, unused matrix cells are avoidable: lay out only actual records grouped by target. For large exponent ranges, fitting the full signed vectors at fixed unit spacing increases cell width or requires explicitly charged paging. The twelve-name example reserves enough width for all tails and heads, including the translation control; the renderer rejects an out-of-bounds vector instead of clipping it silently.

### 7.2 Give the symbolic baseline every advantage it is entitled to

The baseline uses the same forest, candidates, source scores, derived order, preprocessing, and opportunity to return a witness. It checks

\[
W_u r_e=W_v
\]

or, for the dyadic input,

\[
q_i+k_{ij}=q_j.
\]

It may stop at the first failure and print that record together with its forest path. In native ID order, \(BC\) is the first nonforest record in this example; the baseline therefore reaches (10) immediately after reference propagation. The figure first draws all reports and the implemented observer scans every pixel.

With the full source model, the baseline can also derive (9), identify the remainder classes, and print the \(K_{3,5}\) description directly. The construction gives the drawing no exclusive access to that reasoning.

Thus **no total-work advantage for a yes/no decision, a first witness, or this computed support summary is established**. The baseline can obtain those outputs with less rendering and acquisition work. The reason to retain the atlas is the requested output: a persistent spatial field in which every native comparison, its relative departure, and the relation among groups remain inspectable. That is a capability demonstrated by the specified observer and the saved figure, not a proven human speed advantage over an equally informative table.

### 7.3 Select according to the intended output

| Intended use | Appropriate result under these assumptions | Reason |
|---|---|---|
| Check a particular three-edge cycle | Read and multiply its three labels | The location is supplied; spatial search adds nothing |
| Decide exact consistency and return one witness | Forest calculation and a short native certificate | Same inference, without drawing and rescanning all reports |
| Inspect every reference-relative discrepancy and select premises to examine | Registered atlas plus exact record lookup | The requested complete spatial field is explicitly produced |
| Obtain only the count or the \(K_{3,5}\) classification | Numerical or symbolic summary | The geometric acquisition is unnecessary for that output |
| Check exact arbitrary rational equality below metric resolution | Integer cross-products or aligned numeral strips | Exact arithmetic preserves distinctions the metric plot loses |
| Judge rounded-measurement feasibility | Interval constraints and a feasible-potential figure | Exact endpoint coincidence expresses the wrong model |
| Identify which report is erroneous | Add a reliability or error model before choosing a display | The native comparisons alone do not identify a culprit |

These choices apply the same principle: preserve the native consequence the user actually needs, make it available through the declared measurements, and charge the complete route. A figure is not selected merely because a relationship can be drawn.

## 8. Negative results and usable repairs

### 8.1 A fixed-scale logarithmic figure cannot resolve every rational discrepancy

Consider

\[
r_{AB}=1,\qquad r_{BC}=1,\qquad r_{AC}=(N+1)/N.
\]

For every positive integer \(N\), the cycle product differs from one. Nevertheless,

\[
0<\ln(1+1/N)<1/N.
\]

At \(S\) pixels per natural-log unit, choose \(N>2S\). With an integer reference origin and nearest-pixel endpoint positions, zero and the nonzero logarithmic displacement round to the same pixel. The geometric channel gives identical endpoint positions despite opposite exact-consistency answers. The printed rational labels remain different; the impossibility is not about every bit of the full labeled page.

More generally, a fundamental cycle uses at most \(n\) records. If each numerator and denominator is less than \(2^B\), its product is \(P/Q\), with \(P,Q<2^{nB}\). If \(P\ne Q\), the larger-to-smaller quotient is at least \(1+2^{-nB}\). A safe uniform geometric resolution based solely on these bounds can therefore be exponentially fine. The triangle above already requires exponentially fine metric resolution in the bit length of \(N\). A renderer that adaptively magnifies tiny differences must pay to compute the scale and draw/read the enlarged figure.

This result is restricted to the specified magnitude-preserving, quantized geometric channel. A renderer allowed to solve the predicate can print a single answer bit. Finite page capacity alone does not rule out that different route.

### 8.2 An exact repair is aligned integer arithmetic

Write \(W_u=P_u/Q_u\), \(W_v=P_v/Q_v\), and \(r_e=p_e/q_e\). Then

\[
W_ur_e=W_v
\iff
A_e:=P_up_eQ_v=B_e:=Q_uq_eP_v. \tag{12}
\]

Compute both positive integers and draw their zero-padded binary digits with equal bit significance in the same columns. A generic pixel/bit comparison can find a differing digit. Their widths are \(O(nB)\), and no logarithmic precision or integer factorization is needed. Every integer and digit is drawn uniformly; the construction need not preselect a differing bit.

For \(N=1024\), the delivered repair displays 1024 and 1025 in eleven-bit strips. The 32-pixel natural-log plot merges their endpoints; the numeral strips differ in their last digit. This is a workable exact figure and also an example where ordinary numeral comparison is the better reading. The symbolic baseline receives the same cross-products and can compare them directly.

### 8.3 When a small known prime set gives exact geometric coordinates

There is another exact construction when preserving multiplicative composition spatially is useful. Let \(\mathcal P\) be the primes dividing the supplied numerators and denominators, and map

\[
r\longmapsto (\nu_p(r))_{p\in\mathcal P}\in\mathbb Z^{\mathcal P}.
\]

Unique prime factorization implies that this map is injective and turns multiplication into coordinatewise addition. Propagate these integer vectors along the forest and draw the two endpoint coordinates for every pair \((e,p)\), with \(e\notin T\). All coordinates agree exactly if and only if every report is consistent. Any mismatch has magnitude at least one in some prime coordinate and produces the same native cycle witness.

The code factors only input numerators and denominators, then **adds** valuation dictionaries along the forest. It does not refactor the longer path products or invoke the consistency solver before constructing the coordinate pairs. Plain trial division is a complete algorithm with at most \(O(m2^{B/2})\) candidate divisions in a coarse worst-case bound, each acting on at most \(B\)-bit input integers. This is an upper bound for that algorithm, not a claim about a lower bound for factorization. The number of prime facets is at most the total input bit length, and every facet's drawing and scan must be paid for.

For dyadic data, the two coordinate systems coincide: \(\nu_2(2^k)=\log_2(2^k)=k\). For general data, prime coordinates express exact multiplicative equality; they do not express numerical closeness to one. The ordinary rational baseline avoids factorization and remains preferable when exact decision is the only objective.

### 8.4 Finding a defect and checking its certificate have separate lower bounds

Suppose \(M\) disjoint candidate patches can independently be the only defective patch, and the all-agree image is also legal. If an observer has not queried one patch, the observations so far agree with both the all-agree input and the input whose sole defect lies there. A deterministic zero-error observer must therefore inspect every patch before certifying agreement. Under the uniform single-defect distribution, an observer still required to be correct on the all-agree input needs at least \((M+1)/2\) patch queries in expectation; a nonrepeating scan attains the bound. Each failed query reveals only that its queried patch is empty. Retaining the all-agree input matters: a separate promise of exactly one defect would permit inferring the final unqueried location. Even this statement grants a stronger patch-query primitive than the implemented pixel reader.

On the native side, take a graph consisting of one \(n\)-cycle with nonunit product. Deleting any edge leaves a forest, which always admits weights. Any inconsistency certificate from its original edge records must therefore use all \(n\) reports. A small closure gap does not make their exact multiplication free. A trusted precomputed summary changes the access contract and must be credited equally to the baseline.

### 8.5 Contradiction does not identify the report at fault

For \(r_{AB}=2\), \(r_{BC}=2\), \(r_{AC}=5\), consistency is restored by changing either of the first two ratios to \(5/2\), or the third ratio to 4. Nothing in the three native equalities chooses among those repairs.

Reference choice likewise changes the support drawn in the worked example:

| Reference star | Number of nonzero native comparisons |
|---|---:|
| A | 15 |
| B | 20 |
| C | 12 |
| H | 15 |

Existence of a contradiction is invariant under that choice; the marked support and magnitudes are not. The displayed \(K_{3,5}\) is neither a unique fault map nor a minimum repair set. A figure for blame assignment needs additional native reliability assumptions; moving marks cannot supply them.

## 9. Changing the intended use changes what should appear together

Keep every native number in (2), but interpret the reports as rounded measurements:

\[
\left|\log_2(w_j/w_i)-k_{ij}\right|\le\tfrac12. \tag{13}
\]

Now the weights

\[
w_i=2^{s_i/7}
\]

satisfy every report, because nearest-integer rounding here has error at most \(3/7<1/2\). The exact model has no solution; the rounded-measurement model does.

The new figure must compare a feasible predicted difference with its allowed interval. It must not simply put half-unit bands around the old exact forest candidate \(q\). That candidate has fifteen unit residuals, and failure of that particular candidate does not prove that the interval constraints are infeasible. Equality-based propagation fixes reference values too strongly for the changed problem.

For rational interval bounds, feasibility is a system of difference inequalities: each \(L_{uv}\le x_v-x_u\le U_{uv}\) supplies the two directed upper bounds \(x_v\le x_u+U_{uv}\) and \(x_u\le x_v-L_{uv}\). A cycle whose upper-bound sum is negative contradicts these inequalities by addition. Conversely, if there is no such cycle, add a new root with zero-weight edges to every vertex and let \(x_v\) be the minimum path weight to \(v\). Removing a nonnegative closed subwalk never increases path weight, so minima are attained among the finitely many simple paths. These minima satisfy every upper bound by extending a minimum path by one edge. This gives a complete finite construction or a negative-cycle certificate. In this example the native source explicitly supplies the feasible candidate \(x_i=s_i/7\), so no search is needed to verify (13).

![The changed question is expressed by allowed bands around a feasible prediction](generated/Q193-tolerance.png)

The delivered tolerance figure plots every difference between a reported exponent and the source-predicted exponent, with the allowed band \([-1/2,1/2]\). It changes both the preprocessing and the relation to be inspected. The report list has not changed.

A change of subject can alter the coordinate law as well. Additive offsets use signed lengths directly; no logarithm is needed. If a native model identifies values modulo a period, the comparison is equality modulo that period, so a circular phase coordinate can be appropriate. Scalar additive lengths cannot faithfully express noncommuting composition: any scalar map satisfying \(\phi(ab)=\phi(a)+\phi(b)\) also gives \(\phi(ab)=\phi(ba)\). Thus a subject in which those products must be distinguished needs another coordinate system or an ordinary sequence of operations. These are algebraic scope tests, not stylistic preferences.

## 10. Applicability and the complete constructive procedure

The registration method applies when native constraints equate a named quantity with a composition of known transformations and reference quantities, and the relevant composition admits the declared spatial realization. For this report it is fully constructive for finite positive-rational graph constraints:

1. Fix the meaning of a report and the required output: decision, witness, all discrepancies, magnitude, or interval feasibility.
2. Use native graph incidence to select a spanning forest and derive the complete family of alternative endpoint equations (3). Retain the report IDs and forest paths.
3. Choose coordinates from the native algebra and the question. Monotone multiplicative magnitude gives logarithms; exact dyadic data give integer logarithms; a small factored prime set gives integer exponent facets; exact arbitrary rationals also admit aligned cross-product digits.
4. Group calculations by equality of their native target names. Draw each report by its native signed vector and place its start using the reference calculation. Render every selected class of report by the same rule.
5. If the source model derives an individual attribute controlling the endpoint equations, use it to order the names. State exactly which additional native facts that ordering uses. Here (9) derives remainder sorting; the ratio-only fallback uses name order.
6. Check coordinate range, resolution, mark distinguishability, and provenance before promising observation. Select the exact symbolic fallback if the geometric distinction cannot fit the device budget.
7. Run the declared measurement process without a witness hint. Charge acquisition, measurement, addressing, and any graph or pattern computation after measurement.
8. Read and verify the located native premises exactly. Give the symbolic baseline the same reference computation, preprocessing, and permission to report a witness.
9. Choose the figure only for the intended output it makes available. If a short list, summary, or sequence has the required consequence at lower cost, use it.

The method supplies an actual derived drawing and an exact reader for the issued diagnostic. It also explains its failure on insufficient metric precision, the restoration by exact arithmetic or integer exponent coordinates, and the changed layout required by a changed native interpretation. It does not mistake removing clutter for discovery, or present successful use of the current figure as evidence of learning after the figure is removed.

## 11. Executed verification and replay

Run from the supplied directory:

```bash
python q193.py --output generated
```

The program uses Python's standard library for all mathematics and Pillow for PNG creation. It uses the DejaVu Sans font at `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`. That exact path is present in the execution environment. The SVGs and the standalone HTML do not require Python when viewed. The HTML uses exact `BigInt` arithmetic for its selected three-report product; no external scripts or network services are loaded.

The executed checks include:

| Check | Executed result |
|---|---|
| Native source and exact forest verification | 66 reports; 11 forest edges; 55 remaining comparisons; 15 failures |
| Registered raster, source-derived order | 1,670,240 pixels read; 30 oriented displacements; 15 supplied pairs |
| Registered raster, native ID order | Same recovered pairs |
| Independent translations, same source | 117 apparent oriented displacements; native ratios unchanged |
| Consistent source under those translations | 132 apparent oriented displacements despite exact consistency |
| Four names, all six edge exponents in \(\{-1,0,1\}\) | 729 cases checked against independent enumeration of possible vertex potentials |
| Disconnected graphs, parallel reports, self-loops, general rational examples | Six explicit cases; forest and prime-coordinate criteria agree with their native answers |
| Integer displacement and center-error combinations | 63 finite cases, supplementing (11) |
| Rounded-measurement interpretation | Maximum error exactly \(3/7\) |
| Fixed-resolution defeat | 1024 and 1025 cross-products; both logarithmic endpoints round to pixel zero at the declared scale |

The independent four-vertex enumeration is complete for its stated test family: root edges have exponents in \(\{-1,0,1\}\), so any coherent gauge with root potential zero assigns each other vertex one of those three potentials. The checker enumerates those possibilities directly instead of reproducing the forest algorithm.

The archive supplies source code, native JSON and CSV records, the generated PNG and SVG figures, the interactive gallery, and the complete verification receipt. The hash of the exact generated native JSON bytes is recorded in that receipt so a replay can identify the input. A hash is an identity check, not a claim of temporal blinding.

## 12. Relation to the supplied readings and primary literature

The supplied [Q151 resolution](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/archive/docs/research/addressed/Q151.md) distinguishes a full-file scan from a calibrated scalar read at a known address and supplies indistinguishability arguments for inadequate measurements. This resolution retains that accounting and derives a new spatial registration from the native multiplicative equations, instead of treating the needed relationship as an available visual predicate.

The supplied [diagram-quality discussion](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/docs/domain-problems/diagram-quality.md) separates evidence verification, evidence location, and effects of incidental visual relations. The present controls preserve exact native ratio-vector meanings while changing either name order or registration, and demonstrate different consequences for those two changes.

The supplied [Q192 brief](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9bc7ba3/docs/research/open/Q192-request-01.md) concerns use on a later task after the original depiction is gone. Nothing here measures or claims that outcome. The endpoint established here is recoverability while using this figure.

Larkin and Simon's [*Why a Diagram is (Sometimes) Worth Ten Thousand Words*](https://doi.org/10.1111/j.1551-6708.1987.tb00863.x) analyzes how spatial indexing, available operations, and search affect computational use of informationally equivalent depictions. It does not establish the effectiveness of this particular figure or observer. The matched preprocessing and explicit search bill here address that distinction.

Jiang, Lim, Yao, and Ye's [*Statistical ranking and combinatorial Hodge theory*](https://arxiv.org/abs/0811.1067) treats pairwise data as edge values and distinguishes global potential differences from cyclic discrepancies. That provides mathematical context for the potential/cycle distinction. The exact forest equivalence, logarithmic-coordinate derivation, worked source pattern, raster guarantee, and counterexamples used here have been proved explicitly above rather than inferred from a claim about human perception.
