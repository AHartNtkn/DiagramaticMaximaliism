# Q184-request-02 — Resolution

## Result and scope

The completed result is a **designer-led procedure that derives a worthwhile inquiry and a graphical reading from native mathematics**, followed by two actual applications. The procedure was frozen before a separate source author chose the subjects. A fresh applying designer received the procedure and the public sources, while the author's intended observations remained withheld. The first two subjects were retained. The resulting offers concern matrix products, boundary response and energy, and control of interior currents. None of those inquiries or visual correspondences was specified in the procedure. The complete source-to-question record is preserved; the particular mathematical inventions remain attributed to the designer. [Protocol](DESIGN-PROTOCOL.md), [freeze record](evidence/protocol-freeze.json), [source handoff](evidence/source-handoff.json), [working log](designer/WORKING-LOG.md).

This is the worked mathematical construction permitted by the request. It is not an autonomous algorithm guaranteed to invent an interesting question for every admitted subject. The replay program reproduces the disclosed constructions and checks their consequences; it does not perform the original invention. The evidence is a procedurally separated software-agent handoff and reader audit, not a human perception experiment.

For the figures without their selected answers, open **[Q184-02-reader.html](Q184-02-reader.html)**. The figures and tasks below also precede their respective selected outcomes. The executable bundle retains the original inputs, unsuccessful proposals, first reader response, corrections, proofs, exact certificates, and all six figures.

## 1. The procedure fixed before choosing the subjects

### Admissible input and initial resources

The frozen procedure accepts finite sorted sets and operation/relation tables; finite exact data with their generating model; or an exact symbolic construction together with a declared finite experiment. Its finite sorts have at most 64 elements. Rational and integer calculations are exact. Claims extending beyond an enumerated experiment need a proof. The original evaluation ceiling and the subsequent accounting deviation are reported in §9; the resource declaration has not been silently rewritten. [Frozen contract](DESIGN-PROTOCOL.md).

Three general interests guide the designer:

1. Explain several independently checkable facts by a relation that does less work than separately listing them.
2. Find a distinction that changes a native prediction or construction.
3. Produce a useful construction, or a checkable obstruction to one.

These principles do not name a mathematical predicate, a target question, or a figure family. Shortening a table alone does not suffice: the designer must identify a subsequent prediction, construction, distinction, or justification.

The common mathematical resources are equality, finite sets and functions, substitution, composition, Boolean operations, exact arithmetic, elementary algebra, finite induction, and bounded enumeration. The installed subject-specific query macros and figure macros are empty. The elementary drawing resources are marks, segments, curves, regions, labels, repetition, and distinguishable line styles. Initial reading operations are equality of positions, incidence, adjacency, tracing, membership, ordering, and counting. Additional mathematical knowledge or compound readings must be exposed, derived, and charged.

### Repeatable design instructions

| Step | Required work | Failure test |
|---|---|---|
| Preserve and translate | State native sorts, operations and laws; preserve the inputs and an exact evaluator. Identify every new field. | If an adapter supplies the useful feature, count that feature as mathematical invention. |
| Survey before naming a purpose | Enumerate small native tables or declared experiments in a recorded order. Compare actual equalities, differences and repeated numerical relations. | Do not select the survey by a desired answer or explanatory name. |
| Derive an offer | Give the actual new definition or equation, its motivating comparisons, a proof or counterexample, a precise resulting question, and a fresh consequence. | “Find an invariant” or “choose something interesting” is not a completed step. |
| Derive a reading | List what the consequence requires the reader to compare, trace, distinguish or construct. Assign marks to those dependencies and prove their meaning. | If a required distinction is lost, add information, revise the question or reject the drawing. |
| Test before revealing | Supply a reader-only figure, legend and task; record its prediction before consulting native answers. | Reading a hidden answer field does not count. |
| Compare and vary | Give symbolic and staged routes the same premises, access and costs. Test another subject or a changed law. Finish both offers when a purpose choice remains. | Do not grant an explanation to one route for free or manufacture a failure of staging. |
| Deliver | Preserve sources, actual decisions, unsuccessful attempts, proofs, figures, native checks and costs. | A program that only reproduces the result must not be described as discovering it. |

For a proposed inquiry, write \(q:N\to A\) for the native answer, \(D:N\to V\) for the stated map to visible configurations, and \(r:V\to A\) for the allowed reading. The correctness obligation is

\[
r(D(n))=q(n).
\]

This checks a proposed reading; it does not manufacture an interesting inquiry. If \(D(n)=D(n')\) but \(q(n)\ne q(n')\), no deterministic reader of that configuration alone can answer both cases. Avoiding that collision is necessary, but the designer must still exhibit the reader and its resource use. The applications below supply the missing definitions, inquiries and readings explicitly. [Precommitted comparison](review/PRECOMMITTED-COMPARISON.md), [acceptance conditions](review/COMPARISON-AND-ACCEPTANCE.md).

### What the independent source author supplied

The author selected newly specified mathematical examples rather than importing an existing formal artifact. Source A fixes the sixteen binary \(2\times2\) matrices, their IDs, addition and ordered multiplication. Source B fixes a positive-conductance graph, its equilibrium law, boundary vertices and measurement types. These selections influence what can be investigated; they are not claimed to be neutral or random. Neither public source supplies an inquiry, explanatory target, figure, useful coordinates or subject-specific score. [A source](sources/A/SOURCE.md), [B source](sources/B/SOURCE.md).

After the designer's mathematical proposal and answers were sealed, the private notes were revealed. The author had anticipated noncommutativity and related elementary properties for A. The designer instead developed a two-label word calculus and a local replacement task. For B, the author anticipated linearity, complementary experiments and boundary dependence, and privately checked reciprocity and energy. The designer also reached response and energy, then selected two neighboring interior currents, two controls, a simultaneous cancellation task, and a different conductance-change test. The overlap is disclosed; no claim is made that the designer exhausted the source author's expectations or invented historically new mathematics. [Private selection notes](sealed-author/selection_notes.md), [mathematical proposal seal](designer/MATH-PROPOSAL-SEAL.json), [author comparison](review/AUTHOR-REVEAL.md).

## 2. Source A: from repeated native products to a new word inquiry

### Native specification and the unsuccessful first explanation

For \(A=\begin{pmatrix}a&b\\c&d\end{pmatrix}\), entries lie in \(\{0,1\}\), arithmetic is modulo 2, and its native ID is \(8a+4b+2c+d\). Addition is entrywise; multiplication is ordinary ordered matrix multiplication. The first survey projected all sixteen IDs and evaluated all 256 addition pairs and all 256 multiplication pairs, in lexicographic order. It introduced no action, image, kernel or classification. [Literal probe code](designer/literal_probe.py), [ordered A probes](designer/probes/A-literal.jsonl).

The actual comparisons included equal output sets for multiplication rows 1, 2 and 3, but different arguments producing zero. Compressing a row by its possible output set fails: rows 1 and 2 have the same set \(\{0,1,2,3\}\), yet \(1\cdot1=1\) and \(2\cdot1=0\). The proposed explanation therefore had to retain a distinction about annihilation as well as possible outputs. This rejection was recorded before the figure was selected. [Comparison code](designer/compare_observed.py), [working log](designer/WORKING-LOG.md).

### The designer's added mathematics

The designer introduced

\[
V=\{0=(0,0),\ p=(1,0),\ q=(0,1),\ r=(1,1)\},
\qquad A(x,y)=(ax+by,cx+dy).
\]

This action is a new construction, not a literal input field. Recognizing matrix action, image, kernel and rank-one factorization was designer knowledge. Their needed properties are derived here rather than assumed under those names.

Expanding coordinates gives \((AB)v=A(Bv)\). The action is faithful: \(Ap=(a,c)\) and \(Aq=(b,d)\) recover all four entries. Also \(Ar=Ap+Aq\). Thus the sixteen actions divide exactly into:

- one with both column values zero;
- nine whose column values are \((0,u),(u,0),(u,u)\), for one nonzero \(u\);
- six whose two column values are distinct and nonzero.

For each of the nine middle actions, let \(u(A)\) be its only nonzero output, and let \(k(A)\) be its only nonzero input sent to zero. Define

\[
\varphi_p(x,y)=y,\qquad
\varphi_q(x,y)=x,\qquad
\varphi_r(x,y)=x+y.
\]

The unique matrix with pair \((u,k)\) acts by

\[
M_{(u,k)}(v)=\varphi_k(v)u.
\]

Uniqueness follows because this formula fixes the outputs of \(p\) and \(q\). Its product is

\[
M_{(u,k)}M_{(v,\ell)}(x)
=\varphi_\ell(x)\varphi_k(v)u
=
\begin{cases}
0,&k=v,\\
M_{(u,\ell)}(x),&k\ne v.
\end{cases}
\]

The second equality uses the two-element scalar field: a nonzero scalar is 1. For a nonempty word \(A_1\cdots A_n\) from these nine matrices, induction therefore proves that it is nonzero exactly when

\[
k(A_i)\ne u(A_{i+1})\quad(1\le i<n).
\]

If it is nonzero, its pair is \((u(A_1),k(A_n))\). The induction extends the claim to arbitrary finite words; checking triples alone would not do that. Independent implementations check all 81 pair products and all 729 triples, including both parenthesizations. [Full derivation](designer/PROPOSAL.md), [independent A audit](independent/audit_A.py), [consequence verifier](designer/independent/verify_consequences.py).

The newly worthwhile inquiry is now precise: **predict a longer native product, and choose a local factor replacement that makes it zero, using adjacent comparisons and two outside labels**. It explains the repeated rows and yields both a prediction and a construction beyond the motivating pair comparisons. It meets interests 1 and 3 without having been an installed task.

### Figure A1 and task — before the selected answer

![Nine matrices drawn by nonzero output and nonzero zero-input](designer/rendered/A-pair-worksheet.png)

**Legend.** Each labeled stroke denotes the ordered pair \((u,k)\), not an action arrow. The same three heights denote \(p,q,r\) for both endpoint roles. Compare the right height of a factor with the left height of its next factor. Equal heights force zero. If every adjacent comparison differs, retain the first left height and last right height, then select the unique stroke with those endpoint heights. Crossings, angles and lengths have no additional meaning.

**Task.** Read \(12\cdot1\cdot5\cdot10\). Then replace its second factor by 1, 2 or 3: which choices make the product zero?

The geometry is derived from the product proof: the reader needs equality tests for \(k(A_i),u(A_{i+1})\) and recovery of the outside pair. An injective assignment to three heights supplies exactly these tests. The native meanings and the new compound reading were introduced after the native investigation. [Drawing code](designer/build_design.py), [actual SVG reader](designer/read_and_compare.py).

### Selected answer and native check

The relevant pairs are

\[
12=(p,r),\quad1=(q,p),\quad2=(q,q),\quad3=(q,r),
\quad5=(r,p),\quad10=(r,q).
\]

For the original word, the comparisons are \(r\ne q\), \(p\ne r\), \(p\ne r\). Its pair is \((p,q)\), so its ID is **8**. Replacements 1, 2 and 3 give **8, 8 and 0**, respectively. For replacement 3 the middle adjacent pair satisfies \(r=r\).

Independent native successive products are \((12,4,4,8)\), \((12,8,4,8)\), and \((12,12,0,0)\). They verify both the product and the constructed annihilating replacement. [Answers and certificates](designer/ANSWERS.md), [pair certificate](designer/independent/A-pair-certificate.json).

### Figure A2: a finished alternative when arbitrary factors matter

![All sixteen matrices drawn as actions on three nonzero binary pairs](designer/rendered/A-action-worksheet.png)

**Legend and task.** Each segment joins an input mark \(v\) to its output \(Av\). Only marked endpoints denote incidence. Repeated labels on different cards denote equal native values. To multiply, trace \(p\) and \(q\) through the factor cards from right to left; zero stays zero. These two final outputs recover the matrix columns and its ID. Read \(7\cdot11\cdot14\) and \(12\cdot7\cdot1\cdot14\).

**Native results.** The first word sends \(p\mapsto q\) and \(q\mapsto p\), giving ID **6**. The second sends both to zero, giving ID **0**. Independent successive products are \((7,13,6)\) and \((12,8,0,0)\). The reading follows from action composition and faithful column recovery. [Supplement verifier](designer/independent/verify_supplement.py).

The two-height convention is undefined for the six invertible IDs: they have three distinct nonzero outputs and no nonzero input sent to zero. The concrete clarification is whether factors are restricted to the nine matrices and adjacent zero tests are the priority, or whether arbitrary factors must be accepted. A1 has nine strokes; A2 has sixteen cards and 48 segments. Both complete drawings are supplied; no claim is made that these are optimal among all possible encodings.

## 3. Source B: from numerical equalities to a boundary construction

### Native model and the comparisons that motivated the offer

The second source is a graph on vertices 0 through 11 with eighteen positive rational conductances. Boundary order is \(B=(0,1,2,9,10,11)\); the other six vertices are interior. Given boundary temperatures \(s\), native temperatures satisfy

\[
t_b=s_b\quad(b\in B),\qquad
\sum_{w\sim v}c_{vw}(t_v-t_w)=0\quad(v\notin B).
\]

An edge listed as \((u,v)\) has current \(j_{uv}=c_{uv}(t_u-t_v)\); boundary injection is \(q_b=\sum_w c_{bw}(t_b-t_w)\). The author supplied all 64 binary boundary experiments, with twelve temperatures, eighteen currents and six injections per experiment. The designer evaluated them in their declared order and matched all 2,304 supplied numbers. [Native model](sources/B/SOURCE.md), [edge data](sources/B/edges.csv), [literal B probes](designer/probes/B-literal.jsonl).

Observed relationships included the zero experiment, the sum of experiments 1 and 2 equaling experiment 3, and swapped boundary injections such as

\[
q_1(e_0)=q_0(e_1)=-3551/3479.
\]

Here \(e_b\) means a unit value at boundary vertex \(b\), not a native experiment number. All fifteen swapped pairs and all 2,304 recombinations from the six unit experiments subsequently agreed. These are recorded comparisons of native measurements, not supplied explanatory features. [Observed comparisons](designer/probes/observed-comparisons.json).

### Derivation of a new boundary-only network and energy quantity

Write \(T(s)\) for the native temperatures. To prove uniqueness, subtract two solutions with the same boundary values. Their difference \(h\) is zero on the boundary and has zero interior equilibrium sums. Edgewise expansion gives

\[
\sum_v h_v\sum_{w\sim v}c_{vw}(h_v-h_w)
=\sum_{\{u,v\}}c_{uv}(h_u-h_v)^2.
\]

The left side is zero; all conductances are positive. Every edge difference vanishes, and the graph is connected to the prescribed boundary, so \(h=0\). Linear combinations of solutions solve the corresponding combined boundary problem. The six verified unit solutions therefore prove existence and linearity for every rational boundary tuple, beyond the 64 experiments.

The designer introduced the response matrix \(R_{ij}=q_i(e_j)\). A second edgewise expansion gives

\[
\sum_{i\in B}s_iq_i(t)
=\sum_{\{u,v\}}c_{uv}
\bigl(T_u(s)-T_v(s)\bigr)
\bigl(T_u(t)-T_v(t)\bigr).
\]

Interchanging \(s,t\) proves symmetry of \(R\). Constant boundary data give a constant solution and zero injections, hence \(R\mathbf1=0\). In this specimen every off-diagonal entry is strictly negative; the exact entries are checked in both independent audits. Define new pair weights \(g_{ij}=-R_{ij}>0\). Then

\[
q_i(s)=\sum_{j\ne i}g_{ij}(s_i-s_j).
\]

This constructs a different network on just the six boundary vertices with fifteen pair edges. Its injections equal the original boundary injections for every rational assignment. These fifteen new edges are not identified with the original eighteen physical edges. [Independent boundary certificate](designer/independent/B-boundary-certificate.json), [separate residual audit](independent/network_audit.py).

Define the new energy quantity

\[
E(s)=\sum_{\{u,v\}}c_{uv}(T_u(s)-T_v(s))^2.
\]

The same expansion and interior equations prove

\[
E(s)=\sum_i s_iq_i(s)
=\sum_{i<j}g_{ij}(s_i-s_j)^2.
\]

For a binary boundary assignment with selected set \(S\), pair terms within \(S\) cancel in the sum of injections. Thus

\[
\sum_{i\in S}q_i=E(s)=\sum_{i\in S,\ j\notin S}g_{ij}.
\]

The new inquiry is **predict boundary injection and total native energy using the constructed boundary network, and read a binary selected set as a weighted cut**. The response map, energy quantity and boundary construction are designer additions. Recognition of linear response, reciprocity, elimination and energy identities was prior designer knowledge; the equations above discharge the required proof obligations. The payoff is a native prediction outside the binary data and a derived aggregate quantity, meeting interests 1 and 3.

### Figure B1 and tasks — before the selected answers

![Fifteen constructed boundary pairs with exact weights and selected endpoint marks](designer/rendered/B-boundary-pair-worksheet.png)

**Legend.** Every row joins two marks denoting a boundary pair. Repeated marks with the same label denote the same native vertex. Divide every printed numerator by 20,874. Length has no weight meaning. A filled mark denotes membership in \(S=\{0,2,10\}\).

**Tasks.** Select rows with exactly one filled endpoint. Sum their weights to predict total injection through \(S\), and thereby native energy, for \(s=(1,0,1,0,1,0)\). Then use the five rows incident to 0 to predict \(q_0\) for \(s=(2,-1,3/2,0,4/3,-2)\).

The reading combines endpoint membership and exact rational arithmetic. The extra arithmetic is an explicit reader resource. Separate pair rows make the two endpoint tests unambiguous; the visible construction is justified by the cut identity, not by a graph-layout convention assumed before the source arrived.

### Selected answers and native checks

The nine selected numerators are

\[
21306,9720,25938,44772,3366,12376,4137,54861,63810.
\]

Their sum is 240,286, so the injection and energy are

\[
\boxed{120143/10437}.
\]

For the rational tuple, the five differences from boundary 0 are \(3,1/2,2,2/3,4\). Therefore

\[
q_0=rac{21306(3)+6804(1/2)+9720(2)+864(2/3)+25938(4)}{20874}
=\boxed{31848/3479}.
\]

A separate exact solve of the original twelve equations agrees. It also gives energy \(22136939/250488\), matching the new pair formula. The rational tuple was outside the original binary experiments. Its validity follows from the proof of rational linearity and the independent solve. [Native answers](designer/ANSWERS.md), [consequence verifier](designer/independent/verify_consequences.py).

## 4. Source B: a different inquiry about interior control

### How the question and coordinates were selected

The initial observations also showed edge 10 reversing sign between two unit boundary experiments. The designer retained an interior-current inquiry, chose neighboring edge 9 as a companion, and examined the six measured response pairs \((j_9(e_i),j_{10}(e_i))\). Multiplication by the new positive scale \(D=6958\) gives integer pairs. The columns for boundary vertices 0 and 11 are not parallel; the response at boundary 2 has both coordinates negative. This motivates two adjustable controls and one fixed drive:

\[
s=(x,0,1,0,0,z),\qquad
\begin{aligned}
D j_9&=2912x-490-2954z,\\
D j_{10}&=1224x-1869+1683z.
\end{aligned}
\]

The edge choice, controls, fixed coordinates and scale are explicit designer choices, not an exhaustive best-feature search. The resulting question is **whether both neighboring currents can be set to zero within the unit square, and which way they run at other settings**. It supplies a concrete control construction under interest 3. [Recorded choice](designer/WORKING-LOG.md), [exact constructions](designer/constructions.json).

### Figure B2 and task — before the selected answer

![Two zero-current loci in the unit square of boundary controls](designer/rendered/B-control-overview.png)

**Legend.** Horizontal position is \(x=s_0\); upward vertical position is \(z=s_{11}\). These coordinates are controls, not physical vertex positions. The solid line \(C_9\) has \(j_9=0\); the dashed line \(C_{10}\) has \(j_{10}=0\). Positive edge-9 current means \(4\to5\); positive edge-10 current means \(5\to6\).

Writing

\[
h_9(x)=(2912x-490)/2954,\qquad
h_{10}(x)=(1869-1224x)/1683,
\]

gives \(Dj_9=2954(h_9(x)-z)\) and \(Dj_{10}=1683(z-h_{10}(x))\). Hence below \(C_9\) means positive \(j_9\), and above \(C_{10}\) means positive \(j_{10}\). Incidence with a line means zero current.

**Tasks.** Construct a control pair canceling both currents. Determine both directions at \(Q=(1/2,9/10)\). The crossing supplies the geometric construction; use the printed equations for exact rational coordinates. Pixel measurement is not an exact rational solver.

### Selected answer and direct native certificate

Solving the two zero equations yields

\[
\boxed{(x,z)=(38/51,29/51)}.
\]

Their determinant is \(2912(1683)+2954(1224)=8516592\), so this solution is unique. It lies strictly within the unit square. The native temperature tuple, in vertex order 0 through 11, is

\[
(38,0,51,23,29,29,29,18,6,0,0,29)/51.
\]

For interior vertices 3, 4, 5, 6, 7 and 8, the equilibrium numerators are respectively

\[
-28-18+46,\quad-18+18+0,\quad0+0+0,
\quad-33+0+33,\quad9-33+24,\quad-24+6+18.
\]

Every sum is zero, and all boundary coordinates agree. Uniqueness therefore verifies the native solution directly. Since \(t_4=t_5=t_6\), both queried currents vanish. At \(Q\), the point is above both loci: edge 9 runs **\(5\to4\)** and edge 10 **\(5\to6\)**. Independent currents are \(-1209/4970\) and \(2577/69580\). [Supplement certificate](designer/independent/supplement-verification.json).

### Actual graphical feedback: the initial point needed a detail view

The first chosen setting was \(P=(1/2,3/4)\). Its vertical distance from \(C_{10}\) is

\[
3/4-419/561=7/2244.
\]

At the declared 570-pixel unit scale, that is approximately 1.78 pixels. The designer had imposed an 8-pixel separation rule for a categorical visual reading; this is a design assumption, not a measured human threshold. The first full-range plot therefore failed its own rule. The original is retained in [the rejected draft](designer/drafts/first-B-control-overview.svg).

The completed repair uses \(Q\) for the overview and a tenfold detail scale for \(P\):

![Detail view separating the initial control point from its zero-current locus](designer/rendered/B-control-detail.png)

**Task and reading.** Determine both current directions at \(P\). The gap to \(C_{10}\) is now approximately 17.78 pixels. \(C_9\) lies below the entire detail rectangle; its position follows from the overview or its exact equation. Therefore edge 9 runs **\(5\to4\)** and edge 10 **\(5\to6\)**. Independent currents are \(-51/284\) and \(3/3976\). [Exact geometry](designer/geometry.json), [native check](designer/independent/consequence-verification.json).

This changes the scope of the one-panel overview inquiry. Retaining the fine distinction requires another panel or exact arithmetic. A staged method can also make that repair; the result does not establish an unconditional advantage for interleaving question and figure design.

### Changed law: distinguish a surviving construction from changed magnitudes

Double only edge 10's conductance, from 1 to 2. Recomputing the native law gives

\[
\begin{aligned}
10091j_9&=4600x-1286-3766z,\\
10091j_{10}&=2448x-3738+3366z.
\end{aligned}
\]

![Original and changed zero-current loci](designer/rendered/B-control-changed.png)

**Legend and task.** The solid increasing line is original \(C_9\); short dashes give changed \(C_9\). Long dashes give \(C_{10}\) under both laws. Decide whether the previous cancellation controls still work and whether the old magnitudes at \(P\) remain valid. Use the equations to verify exact coincidences.

**Native result.** The cancellation pair remains \((38/51,29/51)\), while the currents at \(P\) become \(-3621/20182\) and \(21/20182\), changing both magnitudes. The common-zero setting has a stronger justification: its native solution satisfies \(t_5=t_6\). Changing the positive conductance of edge \((5,6)\) therefore changes neither endpoint equilibrium equation at this temperature tuple. Uniqueness proves the same solution for every positive conductance on that edge. The diagram distinguishes a preserved zero set from numerical predictions that must be rederived. [Changed-law verification](designer/independent/verify_consequences.py), [zero-setting supplement](designer/independent/verify_supplement.py).

## 5. What the designer invented

| Supplied before the investigation | Introduced during the application |
|---|---|
| A's native matrix IDs, entries, addition and multiplication | The four binary pairs, matrix action, unique nonzero output/zero-input labels, scalar functions, arbitrary-word law, replacement inquiry and two-height reading |
| B's graph, positive conductances, equilibrium equations and measurements | The response map, boundary-equivalent pair weights, energy quantity, weighted-cut reading and fresh rational prediction |
| B's measured edge currents | Choice of two neighboring currents, two controls, fixed drive, simultaneous-zero inquiry, zero-current loci, detail panel and changed-law invariant |
| Elementary marks and basic reading operations | Their compound meanings, exact coordinates, legends, scope restrictions, arithmetic requirements and resolution rule |

The designer explicitly recognized relevant prior mathematics. Naming and proving that mathematics does not erase the inventive choice to apply it. The novelty established here is relative to what the protocol and public adapter supplied: the question families and complete native-to-visual readings were not installed. It is not a claim that rank-one multiplication or linear network response was historically unknown. The decisive additions and their motivating comparisons are recorded before their figures. [Working log](designer/WORKING-LOG.md), [sealed proposal](designer/PROPOSAL.md).

## 6. Fair comparison with symbolic exploration and staging

The compared routes receive the same native sources, exact arithmetic, general interests, designer knowledge and mathematical derivations. The derivation prefix is charged once to each route rather than supplied as free preparation. The implemented comparisons are retrospective calculations from disclosed mathematics, not three independent invention experiments. Mathematical invention, proof and layout effort is unmeasured; no total-time or human-speed ranking follows.

| Work | Symbolic route | Figure route |
|---|---|---|
| Source translation and native survey | Same literal inputs and evaluations | Same |
| Question formation and proof | Derive the action/product law, response/energy identities and two-control equations | Same |
| A restricted word | Compare symbolic \(k,u\) values and recover the outside pair | Compare endpoint heights and retrieve a stroke |
| A arbitrary word | Compose actions on \(p,q\) and recover the columns | Trace those two inputs through cards |
| B cut and rational injection | Sum the derived pair terms | Select visible pair rows and sum their labels |
| B current signs | Evaluate two affine expressions | Compare vertical position with two loci |
| Exact cancellation coordinates | Solve the two rational equations | Same exact solve, with the crossing supplying the construction |
| Preparation unique to depiction | No figure layout | Coordinates, styles, legend, clipping, rendering and detail panel |

The first comparison program incorrectly reused data parsed from the SVGs in its symbolic route. That execution did not support a claim of independent symbolic recovery. The original is preserved, and the corrected symbolic program reconstructs its answers directly from common mathematical data without reading drawings or graphical results. The repair and its check are documented with the executable deliverables. This correction changes the evidence for the comparison, not the mathematical questions or native answers.

For A1 and B1, the actual chronology is itself a **genuinely generative staged solution**: native observations led to new definitions, proofs and questions; only then were the drawings derived from the required readings. The question was not handed to the staged method. B2 adds the recorded resolution feedback. Calling all question-first reasoning a failure would misdescribe this successful handoff.

Separate decisions suffice when an inquiry is accompanied by a verified reading contract specifying its domain, required distinctions, precision and resources, and the second stage constructs a drawing meeting that contract. If selecting among a finite set \(Q\) of generated inquiries with maxima attained, let \(\mathcal D_B(q)\) be the drawings admitted at reader budget \(B\). Exact staging uses the graphical envelope:

\[
\max_{q\in Q,\ d\in\mathcal D_B(q)}W(q,d)
=\max_{q\in Q}\ \max_{d\in\mathcal D_B(q)}W(q,d).
\]

An empty inner set has a bottom value. This equality concerns already generated inquiries; it does not discover them. A native-only ranking can ignore depiction costs when every retained inquiry has a suitable drawing and the best depiction adjustment is constant across them. Without such a condition, ignoring feasibility can change the decision. The concrete 1.78-pixel case demonstrates the issue for the specified one-panel contract; it is not a lower bound on all possible figures. [Comparison conditions](review/COMPARISON-AND-ACCEPTANCE.md).

## 7. Concrete choices and both enabled figures

Different offers are not intrinsically incompatible: a reader may use all six figures. Under a constraint of one worksheet and one initial reading lesson, their priorities compete. The clarification is now attainable because each answer selects a completed mathematical offer.

| Clarification | First completed offer | Alternative completed offer |
|---|---|---|
| Must products accept arbitrary matrices, or are the nine restricted factors the relevant domain? | A1: nine strokes, adjacent zero tests and outside-pair recovery | A2: all sixteen actions and two traces through arbitrary factors |
| Is the network objective external injection/energy across boundary assignments, or control of neighboring interior currents? | B1: fifteen weighted boundary pairs | B2: two zero-current loci on the stated control slice |
| Must the fine distinction at \(P\) be read visually while retaining the full unit range? | Full-range overview plus a detail panel | One overview using \(Q\), or exact arithmetic for \(P\) |

The figures have different scopes. A1 supplies no \((u,k)\) for an invertible matrix. The boundary-pair worksheet does not supply the internal transfer coefficients used for edges 9 and 10. The two-control plot fixes four boundary coordinates and does not answer arbitrary six-coordinate boundary assignments. These are limitations of the supplied readings, not claims that the original full source cannot answer those questions. The finished deliverable retains both purposes without inventing a user preference or requiring the user to originate the inquiry.

## 8. Reader test and corrections

A separate software reader received only the reader pages and six PNGs. It recorded its predictions before native comparison. Its initial raw-HTML read exposed some embedded visible SVG coordinates; the trial is therefore not described as strictly image-only. The original response is preserved unchanged. [First reading](reader-trial/FIRST-READING.md).

The first reader correctly performed the arbitrary-factor traces, boundary row selection and arithmetic, control construction, current-direction readings, and changed-law distinctions. It also found a real mismatch: the A page described a common-height rule, while an outdated PNG still placed all three left endpoints at the middle height. Under literal height comparison that PNG selected replacement 2; under its endpoint labels it selected replacement 3. The first failure is retained rather than replaced with a successful reading.

The sealed SVG and embedded HTML already used the correct three heights. The PNG had been generated before that revision and was omitted from the first artifact seal. Regenerating the preview from the sealed SVG resolved the mismatch. The corrected preview set is separately frozen, and the repeated A1 reading and native comparison are recorded separately. A reconstruction of the earlier image is explicitly identified as a reconstruction, not the original reader's cached bytes. This is a delivery/versioning correction in addition to the earlier mathematical and geometric failures.

The formal reader uses actual SVG stroke endpoints, labels, row membership and locus order. Native certificates are produced by an independent matrix implementation and a twelve-equation forward-elimination network solver; the supplied source evaluator uses a different six-interior-variable elimination. The independent source audit also checks all 64 existing records directly against every boundary, current, injection and equilibrium equation. Thus the proof, native computation and visible-reading checks have distinct roles. [Independent checker](designer/independent/verify_native.py), [separate source audit](independent/network_audit.py).

## 9. Costs, the budget deviation and reproducibility

The record distinguishes complete native calls from derived arithmetic, cached lookups, mathematical invention, layout and reading. Internal helper calls within an already counted native operation are not counted again as complete evaluations. The author counted its private checks and reconstructed public-generation counts from the loops of the single executed generator; that reconstruction is not presented as an instrumented runtime count. [Author accounting](review/AUTHOR-REVEAL.md), [designer ledger](designer/costs.json), [A reviewer ledger](independent/A-native-audit.json).

| Recorded phase | Top-level native calls | Scope |
|---|---:|---|
| Source author: binary operations and complete model evaluations | 94,173 | Public generation, private checks and private controls |
| Source author: additional standalone A calls | 48 | 32 entry projections and 16 constructors |
| Source author: additional standalone B assignments | 64 | Input generation, not equilibrium solves |
| Applying designer: first native survey | 592 | 16 projections, 256 additions, 256 products, 64 solves |
| Applying designer's independent checker: first checks | 3,701 | Literal tables, proposed consequences and final task supplement |
| Separate A reviewer | 544 | 16 constructors, 16 projections, 256 additions, 256 products |
| One archived integrated replay | 4,293 | Repeats the designer/checker computations |
| **Recorded total** | **103,415** | Excludes internal helper calls and the separate cached-query layer |

There are also 871 recorded cached native-table queries in the separate A audit. Adding that layer gives 104,286. Its 64 constructed vector-action evaluations and 6,144 action-table reads are derived work, reported separately. The additional B audit checks existing records and equations without running a new complete native model evaluation. The repaired comparator checks and preview correction likewise use fixed probes, certificates and figures, with zero new native evaluations. Their arithmetic, parsing, rendering and design effort is not zero.

**The inclusive 100,000-call ceiling in the frozen protocol was exceeded.** The recorded top-level total exceeds it by 3,415; counting the separately reported cached native queries raises that excess to 4,286. The first work and separate reviewer subtotal before the archived replay is 99,122, or 99,993 with those cached queries. This identifies a bounded prefix but does not retroactively make the complete record satisfy the original aggregate ceiling. The final result therefore withdraws any claim of full compliance with that resource limit. The source-independent handoff, mathematical identities and figure readings are the positive results; an aggregate-budget success claim is not one of them. [Method corrections](designer/METHOD-CORRECTIONS.md).

For the selected tasks, the recorded graphical reader performs eight restricted-word adjacency comparisons with early stopping, two result-stroke lookups, twelve nonzero action-segment traces, and two matrix-ID reconstructions. The cut task tests fifteen pair rows, selects nine and adds their weights. The four point/current sign decisions use vertical order; exact cancellation uses two rational equations. These are counts of specified operations, not measurements of human effort or proof that a diagram is faster. Source selection, invention, proof, convention and layout effort is explicitly unmeasured. [Reader results](designer/reader-results.json), [corrected comparison](designer/comparison-results.json).

### Reproduction

Extract the archive, change to its `Q184-02` directory, and run:

```bash
python reproduce.py
```

This verifies the delivered file hashes and repeats the native survey, constructions, exact figures, independent native checks, symbolic preparation and graphical reading in a temporary copy. It preserves the delivered files and requires only Python's standard library. A full replay performs **4,293 additional top-level native calls**; it does not redo the author's private preparation.

To verify the package and the corrected method comparisons against fixed native certificates without new native evaluations:

```bash
python reproduce.py --check-methods-only
```

To check only file identity:

```bash
python reproduce.py --verify-only
```

Optional `python reproduce.py --render` uses Inkscape, when installed, to regenerate PNG previews during a full replay. Six SVGs, six corrected PNGs and a self-contained offline HTML reader are already supplied. The HTML embeds byte-identical copies of the sealed SVGs; its answers are collapsed after all tasks. Its structure, offline assets and figure identity are checked by [build_delivery.py](build_delivery.py). No browser-layout or human-usability test is claimed.

## 10. Resolution of the earlier gap

The previous assignment example began after feasibility, counting and grids were selected. The supplied Q172 artifact explains choices under specified distinctions and access while explicitly leaving invention of a graphical convention outside that result. Neither claim by itself resolves the present request. [Q172 source snapshot](context/Q172.md), [provenance](context/PROVENANCE.json).

The present handoff begins earlier. Literal native comparisons preceded the new action, pair law, response map and control coordinates. Those constructions produced questions worth offering; their proofs then specified the visual comparisons needed to pursue them. The two subjects yielded different mathematics and different readings under the same frozen instructions. The author reveal and ordered records identify what was withheld, what overlapped with prior expectations, and what the designer added.

The choice is settled constructively rather than by a unique taste ranking: each offer has a stated reason, a finished figure, a sound reading and a native consequence. The unresolved user priority is represented by completed alternatives with concrete clarifications. No mathematical figure or enabled branch is left for the user to finish. The scope remains designer-led, with the documented evaluation-budget deviation and the explicit absence of a universal invention guarantee.

## 11. Request closure

| Requirement in the attached request | Delivered resolution |
|---|---|
| Begin with native mathematics and no desired question | Both public sources; literal ordered surveys; no supplied explanatory targets or visual correspondences |
| Declare admissibility, interest and reader assumptions in advance | Frozen protocol and hash record, preceding source selection |
| Expose translation and invention | Native-only probe fields; explicit action, pair, response, energy and control constructions; knowledge attribution |
| Derive beyond installed subject-specific questions and conventions | Empty installed macro inventory plus actual new question/reading derivations; inventory emptiness alone is not treated as evidence |
| Test the handoff independently | Separate source author and applying designer; first two subjects retained; sealed proposal before author reveal |
| Give actual figures and a challenge before its result | Six finished SVG/PNG figures and the offline reader with answer disclosure at the end |
| Check consequences in the native source | Independent pair/triple checks, exact equilibrium solves, direct residual certificates and proofs of broader claims |
| Change the subject or law | A versus B; changed conductance with both changed magnitudes and a proved surviving cancellation setting |
| Explain what the designer had to invent | §5 and the contemporaneous working log; executable reconstruction is not called autonomous invention |
| Compare symbolic and genuinely generative staged methods fairly | Equal derivation prefix and costs; repaired independent symbolic calculation; actual staged source-to-question-to-figure derivation |
| Identify feedback or a valid separation condition | Recorded overview failure, completed detail repair and precise reading-contract/envelope condition |
| Resolve competing purposes with concrete figures and clarification | Restricted versus arbitrary matrix products; boundary aggregation versus interior control; both offers completed |
| Find and fix issues revealed by the work | Stale preview corrected and separately sealed; symbolic dependency removed; first records preserved; aggregate-budget overclaim explicitly withdrawn |

The original request is preserved unchanged in [REQUEST.md](REQUEST.md). The primary resolution is this document; the original sealed proposal is an evidence record and must be read with [its correction addendum](designer/METHOD-CORRECTIONS.md). The independent [final design audit](review/FINAL-DESIGN-AUDIT.md) and [reader correction/validation](reader-trial/CORRECTION-AND-VALIDATION.md) document the final checks.
