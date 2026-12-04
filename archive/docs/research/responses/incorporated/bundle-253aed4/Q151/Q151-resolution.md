# Q151 resolved: discover an inspectable relation from legal variation

## Result and scope

There is a constructive relative answer. Given physically identifiable measurements whose dependence on legal source and layout parameters is affine over a finite field, the analyst can derive which measurements to inspect, the relation between their values, its exact mathematical consequence, and an optimal inspection protocol. Neither a cue table nor the support or coefficients of the relation are inputs. The method also returns explicit indistinguishable sources when the task is impossible under the declared observations.

The result is not limited to completeness within an enumerated predicate grammar: under its hypotheses, it decides whether **any function of the measurements** can recover the specified affine task. Its inspection bound applies to arbitrary deterministic adaptive scalar-query readers, including readers using nonlinear computations.

The assumptions do substantial work. They fix the native measurement operations, the recognition conditions for marks, stable physical addresses, legal variations, and affine dependence. They do not discover human salience, arbitrary image segmentation, or unrestricted mathematical meaning. An unrestricted total procedure is impossible; Section 11 proves this using total computable renderers.

The accompanying `discovery.py` implements the finite-field construction on actual PPM rasters and SVG geometry. It learns response matrices from rendered depictions, rather than receiving an observation table. `controls.py` supplies exact-arithmetic checks and diagrams for both requested controls. All programs are complete and use the Python standard library.

## 1. What a warranted reading means

Let \(s\) range over legal mathematical sources, \(\ell\) over their legal rendering choices, and \(d=R(s,\ell)\) over depictions. Keep the reader's physical channel separate from the renderer. Write \(o\in O(d)\) when that channel can return report \(o\) from depiction \(d\). This permits exact samples, quantization, and bounded measurement errors.

For an attainable report, define

\[
K(o)=\{s:\exists\ell\text{ legal for }s,\ o\in O(R(s,\ell))\}.
\]

A report licenses answer \(a\) to task \(q\) precisely when

\[
\forall s\in K(o),\quad q(s)=a.
\tag{1}
\]

For a locatable test \(r\), use all reports with the indicated result:

\[
K_r(b)=\{s:\exists\ell,o,\ o\in O(R(s,\ell)),\ r(o)=b\}.
\tag{2}
\]

Every conclusion licensed by presence must hold on \(K_r(1)\); every conclusion licensed by absence must hold on \(K_r(0)\). Testing the selected specimen alone does not establish either universal statement. Condition on any additional information actually supplied to the reader: named endpoint order, an observed label, or a known source restriction can change these sets.

**Why this is exact.** Two compatible sources with different answers defeat every reader receiving that report. Conversely, if all compatible sources give the same answer, that answer is determined. This is a semantic criterion; without effectiveness assumptions it need not be decidable.

If the requested output includes a reason, specify its acceptance relation \(W(s,a,w)\). A single returned reason is valid only if

\[
\exists w\ \forall s\in K(o),\quad W(s,a,w).
\tag{3}
\]

The weaker statement \(\forall s\exists w\) does not give a reason the reader can return. In the examples below, a short reading has an algebraic justification, and the complete original source remains recoverable. A brief requiring the values of all original terms has a larger cost than a brief requiring just the task bit.

### What “without the relation” can mean

A derived relation adds no information to already available raw observations. Consequently there are three different comparisons:

1. **Observation ablation:** erase specified observations or remove an available measurement operation. Recompute compatible sources.
2. **Restricted reader:** retain the figure but specify a program or operation set that cannot exploit the relation cheaply.
3. **Prepared task reading:** compare the minimum measurements needed for the particular task with the measurements needed to reconstruct the entire source.

Withholding a formula while retaining all measurements cannot by itself establish information loss. Nor does an irrelevant mark impose an unavoidable cost on a reader allowed to ignore it.

## 2. A constructive discovery theorem

Use \(\mathbb F_2\), with addition denoted by \(\oplus\). The same proof works over any effective finite field.

Let the named source parameters be \(x\in\mathbb F_2^n\), and let legal layout or measurement nuisances be \(z\in\mathbb F_2^k\). Every pair is legal. Affine constraints on source parameters can instead be solved first as \(x=x_0+Nv\), with calibration performed only along legal free directions \(v\).

The task is

\[
q(x)=q_0\oplus t^Tx.
\]

An extraction algorithm applied to each actual depiction discovers \(m\) physically locatable measurement sites and returns

\[
y=c+Ax+Bz=c+Mu,\qquad M=[A\ B],\quad u=(x,z).
\tag{4}
\]

The matrices, offset, site list, and source-to-site correspondence are not supplied. The following are supplied or proved:

- how to identify eligible atomic measurements from the medium;
- a stable physical locator for each measurement across calibration and later use;
- a calibrated decoding of measurement values into field elements;
- a proof that the extracted map has form (4) throughout the legal family;
- the permitted reader operations and their costs.

For necessity about the complete figure, also require that no additional source-dependent information is available outside these observations. In our renderers all variable pixels or geometric coordinates are functions of \(y\). The explicit impossibility examples additionally verify equality of complete depicted outputs.

### Theorem 1: derive a relation or an ambiguity

Put \(g=(t,0)\). The following conditions are equivalent:

\[
\begin{aligned}
&q\text{ is recoverable from }y\text{ for every legal }(x,z);\\
&\ker M\subseteq\ker g^T;\\
&g^T\in\operatorname{rowspan}M;\\
&\exists\lambda:\ M^T\lambda=g.
\end{aligned}
\tag{5}
\]

When they hold, return the physical locators for \(\operatorname{supp}\lambda\) and the relation

\[
q_0\oplus\lambda^T(y-c)=a.
\tag{6}
\]

Its presence licenses \(q(x)=a\); its absence licenses \(q(x)\ne a\). Over \(\mathbb F_2\), absence determines the other bit. The output includes the algebraic certificate \(M^T\lambda=g\).

When the conditions fail, return \(h\) satisfying

\[
Mh=0,\qquad g^Th=1.
\tag{7}
\]

The legal inputs \(u=0\) and \(u=h\) give the same observations and different task answers. The displacement specifies exactly which source change can be concealed by a legal nuisance change.

**Proof.** A solution gives \(\lambda^T(y-c)=\lambda^TMu=g^Tu=t^Tx\). Conversely, Gaussian elimination on the inconsistent equation \(M^T\lambda=g\) gives a vector in the kernel of \(M\) on which \(g^T\) is nonzero. The two inputs in (7) then defeat every function of \(y\), not just every linear predicate. The kernel and row-space conditions are equivalent by this same elimination. This proves all implications.

### Construct the inputs to the linear solve

Render \(u=0\) and each of the \(n+k\) unit directions \(e_i\). Extract the actual depictions and match their physical locators. Then

\[
c=E(R(0)),\qquad M_{\cdot i}=E(R(e_i))-c.
\tag{8}
\]

Thus discovery uses \(n+k+1\) complete rendering/extraction calls and a finite linear solve. It derives whether a mark varies with a source coordinate, with a nuisance, with both, or with neither. It derives which joint observations cancel every nuisance while retaining the task.

This experiment identifies an affine map **conditional on the affine law**. It does not prove the law. The executable renderer uses only XOR, fixed permutations, and field constants before a calibrated physical encoding; induction over those operations proves (4) for every size. An unrelated renderer needs its own proof, a sound structural validator, or a complete finite-domain check.

### What the assumptions decide, and what remains to discover

| Supplied assumption | What it decides | What remains derived |
| --- | --- | --- |
| Native extraction contract | Eligible atomic measurements and their physical decoding | Which eligible sites the actual depiction has |
| Stable locators | How a learned address can be used again | The addresses used by the task relation |
| Legal source/layout variation | Which counterexamples must be considered | Which observations depend on each variation |
| Affine response | A complete compressed model for this family | Matrix coefficients, cancellations, relation arity, offset and support |
| Mathematical task | Which source answer matters | Whether and how the depiction determines it |
| Reader operations | What one paid measurement returns | Minimum support, protocol, and design comparison |

This is relative discovery. It does not pretend that the extractor or the affine assumption is neutral. Its substantive choice is the unsupplied joint relationship among measured marks, together with a source-law proof and a sharp reader bound.

## 3. Exactly which source distinctions remain

Let \(J\) be any retained set of sites. Let the rows of \(W_J\) form a basis for the left nullspace of \(B_J\), and set

\[
C_J=W_JA_J.
\]

Two sources permit the same retained report exactly when

\[
x\sim_Jx'
\quad\Longleftrightarrow\quad
A_J(x-x')\in\operatorname{im}B_J
\quad\Longleftrightarrow\quad
C_Jx=C_Jx'.
\tag{9}
\]

Therefore \(C_Jx\) describes **all** source distinctions recoverable from those observations. Every recoverable source function is constant on these equivalence classes and factors through this vector. The number of independent recoverable bits is

\[
\operatorname{rank}[A_J\ B_J]-\operatorname{rank}B_J.
\tag{10}
\]

**Proof.** The possible reports for fixed \(x\) form the coset \(c_J+A_Jx+\operatorname{im}B_J\). Two such cosets agree exactly when their difference belongs to \(\operatorname{im}B_J\); otherwise they are disjoint. A left-nullspace basis detects membership in that image. For (10), take the dimension of the map \(w\mapsto wA_J\) on \(\ker B_J^T\), subtracting its kernel \(\ker[A_J\ B_J]^T\).

This quotient answers the ablation question without making an arbitrary list of “salient mathematical facts.” For a single returned task relation, the reader learns its task bit but may leave many other source coordinates undetermined. Full extraction can support a stronger reading than the relation alone.

## 4. Exact inspection cost, including adaptive readers

Fix a prepared, registered reader. One operation at site \(j\) returns exactly \(y_j\), at positive rational cost \(w_j\). Subsequent arithmetic is free in this query model. No connectivity, global alignment, or whole-image operation is silently priced as one scalar read. Rational weights make the minimum effectively comparable; the executable uses unit weights.

### Theorem 2

The least worst-case cost of any correct deterministic adaptive reader is

\[
D^*=\min_{J:\ g^T\in\operatorname{rowspan}M_J}\sum_{j\in J}w_j,
\tag{11}
\]

with value infinity if there is no such set. Equivalently, minimize the support cost of \(\lambda\) subject to \(M^T\lambda=g\).

**Proof.** A minimizing set gives a nonadaptive protocol by Theorem 1. For the converse, follow an arbitrary purported correct reader on the baseline report \(c\), and let \(J\) be the sites it queries. If their rows do not span \(g^T\), (7) supplies a task-changing displacement invisible at every queried site. Both inputs follow the same adaptive branch, so the reader returns the same answer incorrectly on one input. Therefore that branch must cost at least (11). Repeated queries cannot help in this exact deterministic model.

One feasible relation is found by Gaussian elimination. An exact minimum is constructively obtainable by enumerating site subsets and applying the row-space test. The implementation enumerates supports after a feasibility test and records how many it tried. No polynomial bound for arbitrary minimum-support optimization is claimed. The cumulative family below has a unique coefficient vector, so its optimum also has a direct linear-time formula.

For a support of size \(r>0\), the returned binary protocol uses \(r\) scalar reads and at most \(r-1\) XOR operations plus an optional constant flip. These are instrument and computation counts, not viewing times.

### Acquisition and preparation are separate

A full raster extraction acquires every pixel and performs a flood fill. A full geometric extraction parses the SVG and its visible disk coordinates. Charge these operations on every calibration depiction. If a fresh figure must be fully scanned to locate its marks, charge that scan too. It has already acquired the measured values; do not count the subsequent use of selected values as an additional information-acquisition lower bound.

The constant-query claims concern physical random access to previously registered locations, available after preparation. The executable simulates such queries by parsing the complete fresh file; its trace explicitly records this setup. Its actual file-processing runtime is not two reads. A full-scan-only reader pays linear acquisition for both displays and need not show an asymptotic gain. Fixed registration is an essential part of the claimed online comparison.

## 5. A growing family in two different media

Let the source be a named binary edge sequence \(x_1,\ldots,x_n\). It can describe a chain of binary changes, including a time-indexed swap history. For any task subset \(S\subseteq\{1,\ldots,n\}\), ask

\[
q_S(x)=\bigoplus_{i\in S}x_i.
\]

The task is supplied; no tuple of visual sites is supplied.

The **direct design** encodes the values \(x_i\). The **cumulative design** encodes

\[
p_0=z,\qquad p_i=z\oplus x_1\oplus\cdots\oplus x_i,
\tag{12}
\]

where either global phase \(z\) is legal. This is a lossless change of encoding for the named source:

\[
x_i=p_{i-1}\oplus p_i,
\qquad z=p_0.
\tag{13}
\]

Both designs are rendered in each medium:

| Medium | Actual depiction | Atomic extraction | Interval relation derived by the solver |
| --- | --- | --- | --- |
| Raster | Solid colored rectangles separated by white pixels | Scan pixels; flood-fill nonwhite regions; check rectangle shape; sample calibrated colors | Two selected rectangles have the same color |
| Geometry | Black polygonal path with a visible disk at each registered horizontal slot | Parse visible disk-center coordinates; order by horizontal position; decode one of two heights | Two selected disk centers lie at the same height |

The geometric path supplies positional and adjacency structure. The raster has disconnected colored regions and pixel adjacency. Their physical extraction procedures and costs differ. The algebra is applied only after these procedures have been specified and charged. The SVG contract is the generated visible normal form; parsing arbitrary SVG styles, occlusion, clipping, or invisible records is outside the claim. In particular, a collinear unmarked polyline vertex would not be a valid visible site. Every vertex here has a separated disk. Equal-colored raster regions remain separated by white pixels.

If physical sites are shuffled, the connecting path follows physical display order; its adjacency is not asserted to be source-edge adjacency. The learned correspondence is then required to recover the named source coordinates.

A fixed unknown physical permutation and independent nuisance sites can be added. Calibration learns the permutation's effects and discards the nuisance sites when deriving the task relation. A fresh unlabelled arbitrary permutation is not silently permitted; Section 10 gives the resulting ambiguity.

### The relation is the boundary of the queried edge set

Write \(t_i=1\) for \(i\in S\), and zero otherwise. Substitution of (13) gives

\[
q_S=t_1p_0\oplus
\bigoplus_{i=1}^{n-1}(t_i\oplus t_{i+1})p_i
\oplus t_np_n.
\tag{14}
\]

Thus the solver selects exactly the endpoints of the maximal consecutive runs of \(S\). It is deriving a boundary, rather than searching a supplied list of crossings or congruences. If \(S=[a,b]\), the relation reduces to

\[
q_S=p_{a-1}\oplus p_b.
\tag{15}
\]

Same color or horizontal alignment licenses even parity; different colors or unequal heights licenses odd parity. Both claims quantify over every source and both global phases. Equality does **not** license “no changes occurred.”

If \(r(S)\) is the number of nonempty consecutive runs, the exact costs are

\[
D_{\rm direct}(S)=|S|,
\qquad D_{\rm cumulative}(S)=2r(S).
\tag{16}
\]

**Proof of optimality.** All direct bits are independently variable. Every selected direct bit is necessary. The map \((x,z)\mapsto(p_0,\ldots,p_n)\) is a bijection by (13), so all cumulative value vectors are independently possible. Every nonzero coefficient in (14) is necessary: flipping that value while retaining all other values flips the answer. There are exactly two boundary vertices per run. This also proves the lower bound against adaptive readers directly.

| Task | Direct reads | Cumulative reads | Consequence |
| --- | ---: | ---: | --- |
| All \(n\) bits, \(n>2\) | \(n\) | 2 | Cumulative wins this task component |
| One named bit | 1 | 2 | Direct wins |
| Selected bits in \(r\) runs | \(|S|\) | \(2r\) | The comparison depends on the task |
| Recover every named source bit | \(n\) | \(n+1\) | Direct wins full reconstruction |

The last row follows because changing any one \(p_i\) changes at least one named source bit. The short relation changes the comparison between alternatives: a reconstruction-first policy prefers the direct display, while an interval-parity reader can prefer the cumulative display. This is not an improvement over an already optimal scalar reader; it is the reason that reader can avoid full reconstruction.

The cumulative design uses one additional data mark. Discovery, area, whole-source reconstruction, and the current task's query cost are separate cost components. Neither design dominates for all tasks or all cost vectors.

### Preserve an original-source reason

The certificate is the explicit telescoping identity (13)–(15). All original \(x_i\) remain recoverable; no answer-only badge replaces them. A reader asked to return just the parity can use the short relation. A reader asked to return all individual edge values must acquire enough data for (13), which costs \(n+1\) cumulative reads. The mathematical task determines which output is promised.

If \(p_0\) is removed while \(p_1,\ldots,p_n\) remain, then \(x_2,\ldots,x_n\) remain recoverable, while \(x_1\) and whole-path parity do not. Flip \(x_1\) and \(z\) together to preserve every retained \(p_i\). This supplies the requested explicit account of surviving distinctions.

### Extension from paths to finite graphs

Let a source assign binary values to the edges of a connected finite graph, with the legal-source law that there exist vertex values \(p_v\) such that \(x_{uv}=p_u\oplus p_v\). A query selects an edge set \(T\). Let \(\partial T\) be the vertices incident to an odd number of selected edges. Then

\[
\bigoplus_{e\in T}x_e=\bigoplus_{v\in\partial T}p_v.
\tag{17}
\]

Each internal contribution cancels twice. An empty boundary gives the answer zero from the source law alone; a path gives its two endpoints. Raster patches and geometric vertex marks can both encode these values, with the same source-law reason. `controls.py` checks (17) on every edge selection and vertex assignment for a five-vertex, six-edge example. The proof applies to every finite graph.

If arbitrary edge assignments become legal, a spanning-tree potential drawing need not reveal chord values. On a triangle, edge vectors \((0,0,0)\) and \((0,0,1)\) have identical tree-integrated potentials but different cycle parity. The source-law change invalidates the former zero-read inference.

## 6. A fresh input and a generated edit

The saved fresh trial has eight source bits, a free global phase, two independent nuisance patches or disks, a fixed shuffled placement, and a constant phase inversion. The task is

\[
x_3\oplus x_4\oplus x_5\oplus x_7\oplus x_8.
\]

The generic solver, which does not use (14), derives zero-based physical indices

\[
[1,6,8,10].
\]

On the fresh source the observed symbols at those addresses are \([1,1,1,0]\), giving answer 1. In the raster, the derived rectangle bounds are \((24,8,35,19)\), \((104,8,115,19)\), \((136,8,147,19)\), and \((168,8,179,19)\). In the geometric depiction, the corresponding horizontal addresses are 48, 168, 216, and 264. These are actual locators, not hidden source IDs. `results.json` records the measured symbols, correction constant, and complete reading trace.

Preparation for this trial uses 12 complete depictions: 61,824 distinct pixel acquisitions for the raster, or 132 visible disk-center records for the geometry. Their full parsed byte counts are 723,048 and 9,516 respectively. These are separate native acquisition counts, not interchangeable units. The minimum-support search tests 431 subsets in this trial. These measured counts describe this reproducible input only.

### Generate an edit from legal freedom

Allow the cumulative renderer to choose a traversal order \(\sigma\) of the named source coordinates. The source values and names stay fixed; the cumulative calculation follows \(x_{\sigma(1)},\ldots,x_{\sigma(n)}\). The inverse differences recover every named coordinate using the known, learned correspondence.

For a nonempty selected set \(S\), put its coordinates consecutively, followed by the rest. This order is derived from the task; no proposed repair is passed to the implementation. It creates one selected run, so it achieves two reads. No order can achieve fewer in this family: every individual cumulative value is masked by the free global phase, and the task is nonconstant.

For \(n=6\) and task \(x_1\oplus x_3\oplus x_5\), the generated order is

\[
(1,3,5,2,4,6).
\]

The initial order requires six reads; the new one requires two. The before/after depictions show the same named source. The test suite exhausts every source and phase, reconstructing every named source coordinate on both sides. The repair is legitimate because this traversal order is declared a rendering choice. If the required drawing order is itself mathematical data or a promised reading, the edit is outside the permitted design family and must be rejected.

This is a repair theorem relative to a declared renderer family. It does not claim to invent every possible medium or encoding. The same edit worsens the task \(x_2\oplus x_3\) from two reads to four: those coordinates were adjacent before the change and are separated afterward. Both named-source recovery and the two costs are checked by the program. Without a specified priority between these tasks, the two orders are incomparable.

## 7. Matching versus swap history

### Named two-pair matching

Let \(M:\{A,B\}\to\{R,S\}\) be the named matching. With left heights \(l_A,l_B\) and right heights \(r_R,r_S\), straight segments cross in their relative interiors precisely when

\[
(l_A-l_B)(r_{M(A)}-r_{M(B)})<0.
\tag{18}
\]

The height difference along the two segments is affine, and has an interior zero exactly when its endpoint signs disagree. This proves (18).

Draw A above B and S above R, with pairs A–R and B–S. There is a crossing. Exchange the right-hand positions while preserving those named pairs, and the crossing disappears. If column order is free layout, this edit preserves the entire source matching.

The warranted reading depends on the other observations:

- With both named column orders free and unobserved, either matching permits either crossing bit. The crossing alone identifies neither matching.
- With named endpoint orders known, the crossing bit distinguishes the two matchings.
- With the named endpoint-to-endpoint connections already traced, the matching is known and another crossing query adds no source distinction.

An incidental crossing is not globally useless under every reader model. If order is part of the source or the task, exchanging it is not an object-preserving edit.

An exact optional cost can be stated for a **local tracer**: one operation follows the current stroke to the next intersection or endpoint, and a terminal name is available only on arrival. An uncrossed edge requires one operation; a crossed edge requires two. After the first operation in the crossed case, swapping the unread terminal names preserves the explored trace but changes the answer. This proves the lower bound for that restricted reader. Free global endpoint-order observations would invalidate this particular comparison.

### Time-indexed exchanges

Let \(\tau\) exchange two tokens and let \(H_j\) be a history of \(j\) consecutive exchanges. Then

\[
\operatorname{endpoint}(H_j)=\tau^{j\bmod2},\qquad
\operatorname{ever}(H_j)=[j>0],\qquad
\operatorname{count}(H_j)=j.
\]

Under a source/rendering law that assigns one resolved intersection to each exchange, that intersection warrants an event assertion. The same geometric crossing in a freely laid-out matching has no such temporal meaning.

\(H_0\) and \(H_2\) have identical endpoints and different answers to “did an exchange occur?” and “how many exchanges occurred?” Deleting the two exchanges has the endpoint certificate \(\tau^2=1\), but changes the history. The edit is legitimate for the endpoint quotient and fails the occurrence/count brief. An odd endpoint implies at least one exchange; an even endpoint leaves zero and positive even histories compatible.

The cumulative family retains every event bit as an adjacent phase difference. Its endpoint relation proves even parity, not an event-free history. Reading only that relation is a valid endpoint protocol; erasing all intermediate evidence is a different design decision.

At limited resolution, unresolved intersections need not certify event counts. The explicit history in `controls.py` makes two exchanges at times \(3/8\) and \(5/8\), but agrees with the no-exchange history at every integer sampling time. A minimum event duration/separation law with suitable acquisition, or visible event records, can resolve the difference. Reprocessing identical samples cannot.

## 8. The divided square and finite resolution

For \(a,b>0\), divide \([0,a+b]^2\) by \(x=a\) and \(y=a\). The areas are

\[
a^2,\quad ab,\quad ab,\quad b^2.
\]

The two mixed rectangles are congruent throughout the legal family: exchanging the coordinates swaps them. All four pieces are congruent exactly when \(a=b\). The two square pieces force this condition, and it suffices.

Consequently the family-wide identity is

\[
(a+b)^2=a^2+2ab+b^2,
\]

whereas

\[
(a+b)^2-4ab=(a-b)^2
\tag{19}
\]

shows that replacing the entire area by \(4ab\) works only at equal parameters. The source \(a=1,b=2\) gives the explicit failure \(9\ne8\).

Changing an equal specimen to \(a=2,b=3\) preserves the symbolic partition argument and both areas \(ab\), while removing four-way congruence. It changes the specimen. Thus it is admissible for a brief authorizing another specimen of this parameterized proof, and inadmissible for a brief asking about the original specimen's congruence. The recoverable reason is the common partition argument, with the original and new parameters recorded separately.

No decorative mark is needed to produce the misleading family inference. The boundary and two cuts already induce four congruent pieces at equality, even when every line is needed for the partition. This refutes “every unwarranted relation comes from unnecessary marks.” It does not predict whether a person will actually make the inference.

### What the reader's resolution permits

Specify two direct length measurements, each with absolute error at most \(\varepsilon\). For reports \(\hat a,\hat b>\varepsilon\), let

\[
I_a=[\hat a-\varepsilon,\hat a+\varepsilon],\qquad
I_b=[\hat b-\varepsilon,\hat b+\varepsilon].
\]

With no extra restrictions, the compatible source parameters form \(I_a\times I_b\). Four-way exact congruence is:

- certainly false iff \(I_a\cap I_b=\varnothing\), equivalently \(|\hat a-\hat b|>2\varepsilon\);
- certainly true only if both intervals are the same singleton;
- otherwise unresolved.

For positive \(\varepsilon\), the sources \((1,1)\) and \((1+\eta,1-\eta)\), with \(0<\eta\le\varepsilon<1\), give the same report \((1,1)\) and the same outer side 2, but different exact-congruence answers. Finer positive continuous tolerance alone cannot certify exact equality at the equal specimen.

To guarantee that **every allowed report** on a deliberately chosen unequal specimen certifies noncongruence, the necessary and sufficient separation is

\[
|a-b|>4\varepsilon.
\tag{20}
\]

The reported gap can shrink by \(2\varepsilon\), and it must still exceed the \(2\varepsilon\) certification threshold. These constants concern direct length measurements. If three endpoint positions are measured instead, \(a-b=2x_1-x_0-x_2\) has error bound \(4\varepsilon\), so the calculation must be changed.

For an explicit approximate question, the largest pairwise maximum-norm distance between sorted side-length pairs of the four pieces is \(|a-b|\). Put

\[
d_{\min}=\max(0,\inf I_a-\sup I_b,\inf I_b-\sup I_a),
\]
\[
d_{\max}=\max(|\inf I_a-\sup I_b|,|\sup I_a-\inf I_b|).
\]

The report certifies all four shapes within side-length tolerance \(\delta\) iff \(d_{\max}\le\delta\), and certifies failure iff \(d_{\min}>\delta\). Otherwise that approximate judgment is unresolved. Equation (19) gives the certified residual range \([d_{\min}^2,d_{\max}^2]\).

The common-cut law still licenses exact congruence of the two mixed rectangles at any resolution: every compatible mathematical source has it. If the cuts become independent, \(x=a,y=c\) in a square of side \(s\), the mixed areas differ by

\[
c(s-a)-a(s-c)=s(c-a).
\]

Apparent alignment at finite resolution no longer certifies their equality. An exact common-cut law, a reliable visible assertion, or a separated discrete set of allowed positions would resolve the consequential ambiguity.

## 9. Harmless changes, changed laws, and resolution

The implementation checks translated and recalibrated depictions, a palette exchange, and a global phase change. The response rows and selected support remain the same. These are harmless under the transported registration and calibration. A fresh translated figure without registration is a different reader-access problem.

Changing the task from all-edge parity to a singleton reverses the query preference for \(n>2\). No false assertion is needed to impose extra work: the cumulative design is fully correct but requires two scalar observations for that singleton, while the direct design requires one.

Changing the legal nuisance from one global phase to an independent phase at every cumulative site gives

\[
y_i=p_i\oplus e_i.
\]

For any source, choose \(e_i=p_i\); the entire output is the all-zero value vector. Every source is compatible with the same physical depiction, so no nonconstant source task is recoverable. Saved opposite-answer examples in both media have byte-identical raw depictions.

The complete coarse sensor in the executable identifies the two colors, or collapses both height levels of every disk **and every connecting path vertex**. The saved opposite-answer coarse outputs are also byte-identical. This is a specified device/observation channel, not a claim about an unmeasured human acuity threshold. Collapsing extracted heights while leaving readable slopes would not have proved the same impossibility.

For two known calibrated physical code levels separated by \(\Delta\), bounded scalar error \(\varepsilon\) allows exact symbol decoding if \(\Delta>2\varepsilon\), since their report intervals are disjoint. When they overlap, there is a common report. If only relative height differences with unknown translation are available, the corresponding equality test has different error bounds; the calibrated-level result cannot be reused unchanged.

## 10. Explicit boundaries of relative discovery

### Stable identity of sites

A fixed shuffled layout can be learned. If every fresh depiction may arbitrarily permute unlabelled sites, source \((1,0)\) with one permutation and source \((0,1)\) with the transposed permutation can produce exactly the same display. A query for the first named source bit is then impossible. Visible names, an independently known permutation, or an order restriction resolves the ambiguity. A symmetric task such as total parity may survive it.

### Finite calibration does not certify arbitrary response laws

The zero function and \(f(x_1,x_2)=x_1x_2\) agree on \(00,10,01\), the affine calibration inputs, and differ on \(11\). More strongly, renderers

\[
R(x_1,x_2)=(x_1,x_2),\qquad
R'(x_1,x_2)=(x_1\oplus x_1x_2,x_2)
\]

agree on those calibration inputs, while \(R'(1,1)=R'(0,1)\). The task \(x_1\) is recoverable for \(R\) and not for \(R'\). This is a separating case at the affine boundary.

A nonlinear task can also be readable despite having no affine output expression. With \(y=(x_1,x_2)\), the task \(x_1x_2\) is computed from the two observed bits. The affine theorem is explicitly about affine tasks; rejecting an affine certificate is not a general unreadability result for another task class.

### Measurement extraction can discard evidence

Failure after an arbitrary lossy feature extractor proves only failure for its output. To prove failure for the final figure, either specify that output as the reader's entire observation channel or exhibit indistinguishable complete physical outputs. Our changed-law and coarse-sensor examples do the latter. The main query-cost theorem uses its declared scalar operation set; it does not exclude a newly added global operation with a different cost.

## 11. Why unrestricted total discovery is impossible

Given a program \(P\), use legal sources \((b,t)\in\{0,1\}\times\mathbb N\), task \(b\), and a total computable renderer that visibly prints \(t\) and a bit:

\[
R_P(b,t)=
\begin{cases}
(0,t),&P\text{ halts within }t\text{ steps},\\
(b,t),&\text{otherwise}.
\end{cases}
\tag{21}
\]

Every rendering terminates, since it simulates only \(t\) steps. If \(P\) never halts, the printed bit determines the task. If \(P\) halts, a sufficiently large fixed \(t\) gives identical depictions for \(b=0\) and \(b=1\).

A total procedure deciding whether any inspectable relation answers the task across all legal sources would therefore decide nonhalting. To recall the contradiction directly, a hypothetical halting decider would let a program on input \(e\) loop exactly when the decider says program \(e\) halts on input \(e\), and halt otherwise. Applying it to its own code contradicts either answer. Complementing a nonhalting decider would yield that impossible halting decider.

Thus precise computable source laws and rendering access alone cannot support unrestricted total discovery. A successful relative method needs a decidable structural class, a complete finite domain, or another explicit restriction. This impossibility does not prevent methods for larger decidable classes than the affine one.

## 12. Comparison with the four requested baselines

The cited repository version already distinguishes these stages. Its [raster evidence README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/tools/engines/raster_evidence/README.md) supplies a geometric vocabulary, grid, palette, and complete finite source/render table. Its [spatial quality README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/tools/engines/spatial_quality/README.md) supplies sites, predicates, and costs. The [quality document](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/docs/domain-problems/diagram-quality.md) explains the controls and compatibility semantics. The present construction addresses how to obtain an instance's joint relation and source dependence under a different, explicit access contract.

| Baseline, with the same physical access and costs | What it can establish | Exact comparison |
| --- | --- | --- |
| Geometric or raster feature extraction | Which marks and measurable relations are present | Necessary for physical acquisition. Geometry alone cannot decide whether equal heights mean even source parity under global phase, or nothing under independent drift. The source law supplies that distinction. |
| Scan a fixed predicate grammar | Every relation expressible by that grammar and its search bounds | A grammar containing every affine predicate can return the same answer. Linear algebra synthesizes coefficients directly instead of scanning every predicate. A bounded-arity grammar misses single relations needing more coordinates, unless it is allowed to compose them into larger tests. |
| Compute all compatible source cases | Exact entailment for every task on a complete finite model | On the affine domain it gives the same semantic answer. Equations (8) and (5) use a compressed model: \(n+k+1\) renders instead of actually enumerating \(2^{n+k}\). The latter is the cost of enumeration, not a lower bound on every compatibility algorithm with the affine promise. |
| Optimal inspection of a supplied cue table | Exact optimal reading under the table's declared operations | Under the same scalar reads its optimum agrees with (11). Our work earns the table's missing sites, effects, and certificates. It cannot beat that optimum by renaming a multi-read relation as one free cue. |

A concrete grammar separation is \(y_i=x_i\), with task parity of \(m\) independent bits. Every observation relation depending on at most \(m-1\) bits leaves a task-flipping unobserved bit. The synthesized \(m\)-ary relation succeeds. This is not a claim that unbounded Boolean composition or a complete truth-table method cannot also express parity.

The affine method has no advantage in physical information over a complete case analysis, and no online-cost advantage over an optimal reader with the same observations. Its advantages here are constructive derivation from variation, a compact proof of all-case validity, exact ambiguity witnesses, and support selection without a preauthored cue table. General sparse support search is still exponential in the implemented algorithm.

## 13. Reproduce and audit

From the extracted bundle directory run:

```sh
python3 discovery.py --output examples
python3 discovery.py --test-only
python3 controls.py --output examples
python3 discovery.py --n 10 --seed 999 --output fresh_examples
```

The first command regenerates the main raw depictions, exact PNG previews, gallery, learned matrices, selected relations, proof certificates, ambiguity witnesses, source-preserving edits, and cost records. The last command changes the growing-family size and fixed shuffled fresh trial. No network, external packages, or unfilled code are needed.

The default run verifies:

- 736 affine predictions on actual extracted depictions;
- 5,704 task answers;
- 122 exact minimum-support certificates;
- 512 complete named-source decodings across the proposed edit;
- 512 generic affine-matrix certificates, separate from the cumulative renderer;
- six negative cases, including complete depicted-output collisions;
- 33 matching/area cases and 2,048 graph-boundary cases in the supplementary controls.

These are finite executable checks. The all-size guarantees are proved above. The saved SVG/PPM files have no semantic scene IDs. Captions in the gallery are audit explanations outside the measured figure; the reader's answer never receives the chosen source index.

To use another supported renderer, provide its legal free parameterization, a raw-render function, a physical extraction contract, and a justified affine law. Calibrate; synthesize the target relation; verify its matrix certificate; inspect the returned physical addresses on a fresh depiction; and compare admissible design choices with the same source task and reader. If calibration addresses move, decoding is ambiguous, or the affine premise is unsupported, do not extrapolate the theorem.

## 14. Status of the request

| Requirement | Resolution |
| --- | --- |
| Discover the relation without instance sites, predicates, or correspondence | Theorem 1 and actual-media calibration; assumptions explicitly separated from inferred support and meaning |
| Presence/absence across compatible legal sources | Equations (1)–(7), with exact ambiguity witnesses |
| Source distinctions without the observation | Complete quotient (9)–(10), plus the omitted-phase example |
| True specimen versus invalid general inference | Divided-square proof and finite-resolution twins |
| Correct but more costly reading | Exact singleton and full-reconstruction reversals, with paid scalar operations |
| Consequential inference in growing families and different media | Boundary relation (14), two native extractors, all-size cost proof, and fresh shuffled trial |
| Generate and test a design change while retaining a reason | Task-derived traversal order, inverse source recovery, before/after depictions, and exhaustive source checks |
| Harmless presentation change and changed judgment | Recalibrated translation/palette changes; changed task, nuisance law, graph law, and sensor channel |
| Relative discovery boundary | Nonlinear calibration twins, arbitrary-permutation twins, and unrestricted undecidability |
| Fair baseline comparisons and separate costs | Sections 4 and 12; native acquisition counts and simulated reader traces |
| Inspectable, reproducible positive and negative cases | Complete programs, raw figures, standalone gallery, and verification JSON |

No empirical assertion about attention, misconception frequency, or learning is required for these results. Those are different questions from the warranted inferences and stipulated reader costs settled here.
