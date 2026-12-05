# Q184-02 — applying designer's sealed proposal

## Status, scope, and reading order

Read `READER.html` first. It presents both received subjects, six complete figures, all needed native-to-mark conventions, and the tasks, without printing their selected outcomes. `ANSWERS.md` is the separate answer view. This document gives the design derivations and proofs; it is not a reader-only handout.

Both first received subjects were retained. The source author supplied matrix tables and network equations, data, and literal evaluators. The applying designer read the frozen protocol before readiness, then read only the two public sources. The designer did not inspect round 1, review material, or sealed author interpretation. The exact source bytes are preserved in `source-copy/`; their hashes are recorded in `source-manifest.json`. `WORKING-LOG.md` was appended during work. It records the failed A compression, the initial B resolution failure, and implementation corrections separately.

This is a completed mathematical design handoff by a software designer. The protocol supplied general interests, exact arithmetic, finite comparison, and elementary marks. The applying designer supplied the subject-specific action, explanatory coordinates, questions, lemmas, and layouts. Replay reproduces those disclosed choices; it does not mechanically invent them. No claim about spontaneous human noticing, learning, preference, or reading speed is made.

## 1. Inputs, translation, and initial evidence

### Source A

The native scalar set is `{0,1}` with addition and multiplication modulo 2. There are 16 matrices `[a b; c d]`, identified by `8a+4b+2c+d`; zero is ID 0 and identity is ID 9. The supplied operations are entry projection, construction, addition, and ordered multiplication. The complete source and all three CSV tables are in `source-copy/A/`.

The first survey used entry projections in ID order, then all addition pairs in lexicographic order, then all multiplication pairs in the same order. This required 16 projections and 512 binary-operation evaluations. Every CSV entry matched the literal evaluator. The ordered results are `probes/A-literal.jsonl`.

No vector action or classification was present in the adapter. The JSON fields `sequence`, `source`, `operation`, `arguments`, and `result` serialize native evaluations. They do not introduce a mathematical feature.

Actual compared results included:

- Rows 1, 2, and 3 of multiplication have the same possible results `{0,1,2,3}`, but their zero positions differ.
- Rows 4 and 8 have the same possible results `{0,4,8,12}`.
- `1·2=2`, while `2·1=0`.
- Nine nonzero rows have four possible results; six have sixteen.

The first contemplated compression used a row's set of possible outputs alone. It fails: rows 1 and 2 have the same such set, but `1·1=1` and `2·1=0`. This failure matters because the proposed explanation must predict another multiplication, not merely classify rows. The next construction therefore retains a distinction governing annihilation as well as possible nonzero outputs.

### Source B

The native network has 12 vertices and 18 positive rational conductances. Boundary-coordinate order is `(0,1,2,9,10,11)`; the other six vertices satisfy the weighted equilibrium equations. Each complete evaluation returns 12 temperatures, 18 oriented currents, and six boundary injections. The finite experiments are the 64 binary boundary tuples. The complete law, edge data, experiment data, measurements, and evaluator are in `source-copy/B/`.

The first survey evaluated experiments 0 through 63 in that order. All 2,304 prescribed temperature/current/injection entries matched the supplied table. These evaluations, including all input tuples, are retained in `probes/B-literal.jsonl`.

Viewed numerical observations preceded the explanatory choice:

- Experiment 0 has zero temperatures, currents, and injections.
- The viewed result for experiment 3 is the entrywise sum of results for experiments 1 and 2.
- `q_1(e=1)=q_0(e=2)=−3551/3479`.
- `q_2(e=1)=q_0(e=4)=−162/497`.
- Edge 10 has current `612/3479` at experiment 1, `−225/3479` at experiment 2, and `387/3479` at experiment 3.

Those particular comparisons led to two post-survey checks: all 15 pair-swapped injection entries for the six single-coordinate experiments, and all 2,304 recombinations of the six single-coordinate responses. Both checks had zero mismatches. They use already recorded numbers and incur no further native evaluations. Their literal results are in `probes/observed-comparisons.json`.

### Resource declaration

The initial survey size came from the native cardinalities, not from a requested property. The declared further ceiling was `16^4=65,536` A operation evaluations and `64^2=4,096` B equilibrium evaluations, below 100,000 in total. The actual expenditure is much smaller and is separated by role in §8. Derived arithmetic, design decisions, proof, conventions, and layout are not assigned zero cost merely because they do not call the native evaluator.

## 2. A: derive a new operation, question, and reading

### 2.1 The added action and exact classification

The designer introduces a new four-element set

`V = {0=(0,0), p=(1,0), q=(0,1), r=(1,1)}`

and an operation

`A(x,y) = (ax+by, cx+dy)`, with arithmetic modulo 2.

This is a mathematical addition to the source, not serialization. The designer recognized matrix action, image, kernel, and rank-one factorization from prior knowledge. No theorem under those names is assumed here.

Expanding the two coordinates proves `(AB)v=A(Bv)` for every native pair of matrices and every `v∈V`. For example, the first coordinate of `A(B(x,y))` is

`a(ex+fy)+b(gx+hy)=(ae+bg)x+(af+bh)y`,

which is the first coordinate under the supplied multiplication law. The second coordinate follows by the same expansion with `c,d`. The action determines the native matrix: if `Ap=(a,c)` and `Aq=(b,d)`, its ID is `8a+4b+2c+d`. Thus equality of actions implies equality of native matrices, rather than merely an equivalence of observations.

Every action fixes 0 and satisfies `Ar=Ap+Aq`. Its two column values `Ap,Aq` are arbitrary members of V, giving exactly 16 actions. Classify them directly:

1. Both column values are 0: the native zero matrix.
2. For one nonzero `u`, the column pair is `(0,u)`, `(u,0)`, or `(u,u)`: nine matrices. Each sends exactly one nonzero input to 0, and the other two to u.
3. The column values are distinct and nonzero: six matrices. Their three nonzero outputs are the three distinct members of `{p,q,r}`.

For a matrix in case 2, define `u(A)` to be its sole nonzero output and `k(A)` its sole nonzero zero-input. These are new fields. The exact map is:

| Native ID | u(A) | k(A) |
|---:|:---:|:---:|
| 1 | q | p |
| 2 | q | q |
| 3 | q | r |
| 4 | p | p |
| 5 | r | p |
| 8 | p | q |
| 10 | r | q |
| 12 | p | r |
| 15 | r | r |

For each k define a scalar function: `φ_p(x,y)=y`, `φ_q(x,y)=x`, and `φ_r(x,y)=x+y`. For nonzero v, `φ_k(v)=0` exactly when `v=k`. The nine matrices are precisely the maps

`M_(u,k)(v)=φ_k(v)u`.

This formula proves both existence and uniqueness for every ordered pair `(u,k)`; it is not a table-compression assertion without a native consequence.

### 2.2 Product law and the question it creates

For two such maps, expand:

`M_(u,k)(M_(v,l)(x)) = φ_l(x) φ_k(v) u`.

Since `φ_k(v)` is 0 or 1,

- if `k=v`, the product is native ID 0;
- if `k≠v`, the product is the unique native matrix with pair `(u,l)`.

For a nonempty word `A_1…A_n` from these nine matrices, induction gives

`(A_1…A_n)(x) = φ_(k(A_n))(x) · [∏_(i=1)^(n−1) φ_(k(A_i))(u(A_(i+1)))] · u(A_1)`.

Therefore the word is nonzero exactly when every adjacent comparison

`k(A_i) ≠ u(A_(i+1))`

holds. If nonzero, its pair is `(u(A_1),k(A_n))`. The statement applies to arbitrary finite words, not just the 729 checked triples, because the displayed induction proves it. Associativity follows from action composition and faithful recovery of the native matrix.

The resulting inquiry is: **Can one predict a longer product and choose a local factor replacement that forces zero using only adjacent compatibility and two outside labels?** This fits the protocol's first and third interests. It explains the observed row repetitions, supplies new word predictions, and supplies a local construction. The source tables did not ask this question or provide this two-label operation.

The selected native tasks are the word `12·1·5·10` and replacements of its second factor by 1, 2, or 3. Their complete outcomes and independent native partial products are in the separate answer view.

### 2.3 Derive the figure from the needed reading

The reader needs four operations: identify a factor's two labels, compare the second label of a left factor with the first label of its right neighbor, retain two outside labels, and retrieve the unique matrix with that pair.

The designer assigns p, q, r to three distinct vertical positions, `225,325,425`. For every factor, its left endpoint is placed at the height of u and its right endpoint at the height of k. Three bounded panels group factors by u; each panel has three strokes, one for each k. A native ID is printed on its stroke. The stroke denotes the ordered pair `(u,k)`, not a transformation arrow. No length, angle, slope, or crossing has a further native meaning.

The newly composed reading is:

1. Compare the heights of the adjacent `k` and `u` endpoints.
2. Equal height means the adjacent scalar `φ_k(u)` is 0, so the word is zero.
3. If all heights differ, retain the first left-endpoint height and last right-endpoint height.
4. Retrieve the unique stroke with those heights and report its native ID.

Its soundness is the product law above plus the injective assignment of p,q,r to heights. The geometric comparison therefore has a proved native meaning. It is not an independently installed complete diagram macro.

`figures/A-pair-worksheet.svg` supplies the actual nine-stroke figure. `geometry.json` supplies all coordinates; `build_design.py` repeats them. A first layout centered every left endpoint, so its comparison required reading equal labels. Before sealing, that convention was strengthened to common endpoint heights, making the intended equality directly a geometric alignment. `read_and_compare.py` recovers the pairs from actual SVG stroke incidence and printed IDs, compares the actual endpoint heights, and computes the tasks without importing the native evaluator.

### 2.4 A second finished scope

The two-label convention does not define u,k for the six matrices with three nonzero outputs. An arbitrary-factor task therefore needs more information. The completed alternative `A-action-worksheet.svg` gives all 16 native IDs, with three input marks p,q,r and four output marks 0,p,q,r; a segment denotes the exact action on that input. Only marked endpoints count as incidence. Repeated marks on different cards denote equal native values, not a single drawn mark.

To multiply arbitrary factors, trace p through the cards from right to left and repeat for q; reconstruct the matrix ID from the two outputs. The composition identity proves the reading. The tasks `7·11·14` and `12·7·1·14` exercise the additional scope.

The concrete clarification is whether all factors are restricted to the nine IDs and adjacent zero tests are the priority, or whether arbitrary IDs must be accepted. The former reading needs one comparison per adjacency and one result-stroke lookup; the latter needs two action traces through the factors and one ID reconstruction. Both figures are supplied. This is a comparison of these completed encodings, not a lower bound on every possible depiction.

## 3. B: derive a boundary construction from numerical equalities

### 3.1 Uniqueness and linearity, proved from the native law

Write `T(s)` for the native temperature tuple and `q(s)` for the boundary injection tuple. For any vertex values h, direct expansion edge by edge gives

`Σ_v h_v Σ_(w~v) c_vw(h_v−h_w) = Σ_{u,v} c_uv(h_u−h_v)^2`,

where each unordered edge appears once on the right.

If h is the difference of two solutions with the same boundary values, h is 0 on the boundary and has equilibrium sum 0 at every interior vertex. The left side is 0. Every conductance is positive, so every edge difference vanishes. Every interior vertex in this specimen has a boundary neighbor: 3→2, 4→0, 5→11, 6→2, 7→1, 8→9. Hence h is identically 0. The native solution is unique.

The sum of two solutions solves the equations for the summed boundary tuples; rational scalar multiples behave similarly. Uniqueness therefore proves `T(as+bt)=aT(s)+bT(t)` and the same identity for currents and injections. Existence for arbitrary rational boundaries follows either from the exact solver or from taking the linear combination of the six verified single-coordinate solutions. Thus extending beyond the 64 binary trials is justified by proof, not extrapolation.

### 3.2 A new boundary-only network

Let `e_j` be the boundary tuple with coordinate j equal to 1 and the other five 0. The designer introduces the response entries `R_ij=q_i(e_j)`. Their values are native measurements; assembling them as one map and choosing what to do with it are design steps.

For two boundary tuples s,t, expand one edge at a time to obtain

`Σ_i s_i q_i(t) = Σ_{u,v} c_uv [T_u(s)−T_v(s)] [T_u(t)−T_v(t)]`.

Interior terms vanish by the native equations. The right side is symmetric in s,t, so `R_ij=R_ji`. A constant boundary tuple has the constant solution and zero injections, so `R1=0`. All 15 off-diagonal entries in this specific measured R are strictly negative; this is an exact finite fact checked in the certificate, rather than an unproved generic theorem.

Define a new positive pair weight `g_ij=−R_ij` for `i≠j`. The zero row sums imply

`q_i(s)=Σ_(j≠i) g_ij(s_i−s_j)`.

This constructs a network on just the six boundary vertices, with all 15 pair edges, that reproduces the original boundary injection for every rational assignment. It does not identify those 15 new pair edges with the 18 original physical edges.

Using common denominator 20874, the exact numerators are:

| Pair | Numerator | Pair | Numerator | Pair | Numerator |
|---|---:|---|---:|---|---:|
| 0–1 | 21306 | 0–2 | 6804 | 0–9 | 9720 |
| 0–10 | 864 | 0–11 | 25938 | 1–2 | 44772 |
| 1–9 | 1338 | 1–10 | 3366 | 1–11 | 594 |
| 2–9 | 12376 | 2–10 | 6048 | 2–11 | 4137 |
| 9–10 | 54861 | 9–11 | 2928 | 10–11 | 63810 |

### 3.3 A new quantity and a cut reading

The designer introduces `E(s)=Σ_edges c_uv[T_u(s)−T_v(s)]²`. Edgewise expansion and the interior equations prove

`E(s)=Σ_i s_i q_i(s)=Σ_(i<j) g_ij(s_i−s_j)²`.

For a binary assignment with selected boundary set S, internal pair contributions cancel in `Σ_(i∈S)q_i`; the remaining pair differences are 1. Consequently

`Σ_(i∈S)q_i = E(s) = Σ_{i∈S,j∉S}g_ij`.

The inquiry is: **Can boundary injection and total native dissipation be predicted using a newly constructed boundary-only network, and can a selected set be read by a weighted cut?** This explains the observed pair equalities and gives predictions beyond the motivating measurements: a rational boundary tuple outside the experiment set and a new aggregate energy/cut quantity.

The required reader operation is membership at two endpoints, followed by exact addition. The designer chose 15 separate pair rows, each joining two copied terminal marks and printing its weight numerator. A row is selected exactly when one endpoint belongs to S. This avoids implying that repeated marks are distinct native vertices and avoids crossings with unclear incidence. The lengths are deliberately not numerical weights. Addition of rational labels is a charged additional reader operation; it is not disguised as merely counting visible marks.

The actual worksheet uses `S={0,2,10}`. A second task uses the five rows incident to 0 to compute its injection for `(2,−1,3/2,0,4/3,−2)`. The exact values, native temperatures, and energy checks are in independent certificates and `ANSWERS.md`.

## 4. B: retain an interior-current inquiry and derive control coordinates

### 4.1 Choice and construction

The earlier observed reversal of edge 10 motivates retaining an interior consequence. The designer chooses edge 9 as a companion because its native edge `(4,5)` is incident to vertex 5, as is edge 10 `(5,6)`. Choosing this pair is a discretionary mathematical design choice, not the output of an exhaustive search for the best pair.

The six observed response pairs `(j9(e_i),j10(e_i))`, multiplied by the newly chosen positive scale `D=6958`, are

| Boundary vertex | D·j9 | D·j10 |
|---:|---:|---:|
| 0 | 2912 | 1224 |
| 1 | −252 | −450 |
| 2 | −490 | −1869 |
| 9 | 1288 | 312 |
| 10 | −504 | −900 |
| 11 | −2954 | 1683 |

The columns for 0 and 11 are not parallel; the response at boundary 2 has both coordinates negative. This supports the designer's control slice `s=(x,0,1,0,0,z)`, with terminals 0 and 11 adjustable. This restriction and the common scale are inventions; neither was given as an informative coordinate in the source.

Linearity gives the exact expressions

`D j9 = 2912x−490−2954z`,

`D j10 = 1224x−1869+1683z`.

The new inquiry is: **Can the two controls set both neighboring interior currents to zero within the unit square, and which way do the two currents run at other selected settings?** The control matrix determinant is `8516592`, so the two equations have exactly one simultaneous solution. The answer view supplies the rational solution and an independent direct native-equation certificate.

### 4.2 Derive the reading law

Horizontal position is x and upward vertical position is z. These are control values, not an embedding of the 12 physical vertices. For fixed x, define

`h9(x)=(2912x−490)/2954`,

`h10(x)=(1869−1224x)/1683`.

Then

`D j9=2954[h9(x)−z]`,

`D j10=1683[z−h10(x)]`.

Every multiplier is positive. Thus below C9 means positive native edge-9 current; above C9 means negative. Above C10 means positive native edge-10 current; below means negative. Incidence with a line means that current is zero. Intersecting the two lines constructs a simultaneous cancellation. This proves the new combination of coordinate order, line incidence, and native current direction.

The SVGs use an exact rational drawing recipe with a 570-pixel unit axis. Their serialized decimal endpoints differ from those rational pixel positions by less than `10^−9` pixels, checked by the replay. Exact rational answers are obtained from the printed equations, not inferred from pixel measurement. The sign questions use a declared 8-pixel separation test; that is an explicit design assumption, not a measured human threshold.

### 4.3 Actual feedback from drawing feasibility

The initially selected setting `P=(1/2,3/4)` has vertical separation from C10 of

`3/4−419/561 = 7/2244`.

At the overview scale, that is `665/374≈1.78` pixels, below the declared 8-pixel requirement. The draft figure therefore fails this particular categorical reading under the specified budget, despite the algebra being exact.

The final overview replaces P with the robust setting `Q=(1/2,9/10)` and retains the common-zero construction. A separate detail figure uses `x∈[9/20,11/20]`, `z∈[7/10,4/5]`; P's gap becomes `3325/187≈17.78` pixels. C9 does not intersect that detail rectangle. Its relative position is supplied by the overview or the exact printed equation. Both tasks are therefore finished, with the extra panel explicitly charged.

A one-panel full-range constraint requires choosing the robust overview task or permitting exact arithmetic for P; retaining both visual distinctions requires the additional detail panel. This is a concrete point where drawing feasibility changes the scope of a particular figure's inquiry. It does not establish that interleaving beats every staged design method.

### 4.4 Changed-law control

Double only native edge 10's conductance from 1 to 2. The independently evaluated new control expressions are

`10091 j9 = 4600x−1286−3766z`,

`10091 j10 = 2448x−3738+3366z`.

The old current coefficients fail at P; the new ones pass independent native checks. The C9 locus changes. The C10 locus remains the same because its numerator is twice the old numerator. `B-control-changed.svg` depicts both C9 loci and the coincident C10 locus, using three distinguishable line styles.

There is a stronger native reason for the common-zero setting to survive: when `t5=t6`, changing the positive conductance of `(5,6)` adds zero to both endpoint equations. The same temperature tuple remains a solution; uniqueness makes it the solution. Hence the selected simultaneous zero survives any positive conductance on that one edge, although generic current magnitudes change. The answer view gives the direct rational certificate. The changed-law test therefore exposes both a noninvariant numerical prediction and a justified invariant control setting.

## 5. Complete offers and the attainable clarification

The finished figures support different native consequences:

| Offer | Consequence | Reader resource |
|---|---|---|
| A1: two endpoint heights | Products and annihilating replacements within nine matrices | Nine labelled strokes; one comparison per adjacency; one result lookup |
| A2: complete actions | Products of arbitrary native matrices | Sixteen cards, 48 segments; two traces through the factors; ID reconstruction |
| B1: boundary pairs | Boundary injections and total native energy for arbitrary rational assignments | Fifteen labelled pair rows; endpoint membership; rational arithmetic |
| B2: two controls | Direction and simultaneous cancellation of two native interior currents | Two labelled zero loci; coordinate order; exact two-equation solution |
| B2 detail | Fine distinction at P | A second coordinate panel at tenfold scale |
| B law comparison | Which local predictions survive the specified conductance change | A third line style and rederived coefficients |

The concrete choice is: **Are the required outcomes products of restricted or arbitrary factors; and for the network, boundary injection/energy or local current control? If the latter includes P, is a detail panel or exact arithmetic allowed?** The user need not invent a mathematical question to answer this clarification; both sides already have complete figures and native consequences. There is no asserted single optimum without a purpose and reader budget.

## 6. Matched alternatives, without an artificial victory

`read_and_compare.py` runs a graphical reader on actual SVG marks and two complete retrospective comparator replays. All three have the same public source, initial survey, arithmetic, disclosed mathematical constructions, proofs, native-call budget, and requested native outcomes. Giving the comparators the constructions makes the prior knowledge explicit; it does not establish that they discovered those constructions independently. These are checkable method replays, not a blinded contest or a timing experiment.

### Symbolic exploration

The symbolic alternative follows the same observed row comparisons and six response columns, introduces the same action and response formulas, proves the same lemmas, and keeps them as equations and tables. It computes A words by the exact adjacent-pair formula, arbitrary A words by composition, B cut sums by the response weights, and local currents by the two affine equations. It solves the common-zero pair by exact algebra. All selected native results agree.

Its figure-layout cost is absent, but it still pays for question formation, the action/classification, response/energy proofs, and the table/notation conventions. For a pair of local current signs, it evaluates two affine expressions instead of using two vertical comparisons. For exact coordinates, both methods solve the same two equations. No human speed claim is inferred from this operational difference.

### Question first, then drawing

A successful staged method can derive A1, A2, and B1 symbolically, freeze their exact dependency contracts, then draw the supplied figures without revising the inquiries. For B2 it can retain the exact P question and build the detail panel after a geometric feasibility check. This succeeds on the same source and within the same relaxed two-panel reader resource.

A rigid commitment to the P question, one full-range 570-pixel panel, and an 8-pixel separation requirement is infeasible for the supplied coordinates. The completed staged solution does not conceal that fact: it either adds the same detail panel, permits exact arithmetic, or narrows the full-range task to Q. It is not fairly represented as merely failing because it chose a question before plotting.

Separate decisions are valid when the inquiry is frozen together with a verified reading contract covering domain, distinctions, precision, and resources. Otherwise later figure work can require revising the inquiry or those resources. The positive result here is a usable derived handoff, not an unconditional advantage for interleaving.

## 7. What was supplied, invented, and checked

| Item | Responsibility and status |
|---|---|
| Native sets, IDs, A operation tables, B graph and laws, 64 experiments, literal evaluators | Source author; exact copies preserved |
| Equalities, Boolean operations, integer/rational arithmetic, finite induction | Frozen common background |
| Choosing row outputs and zero positions after seeing the table | Designer comparison choice; logged |
| New pair sort, matrix action, u/k fields, scalar functions φ, product and word law | Designer mathematical construction; fully derived and independently checked |
| Prior recognition of action/image/kernel/rank-one ideas | Designer knowledge, explicitly exposed to all comparator replays; no named theorem assumed |
| Response map R, pair weights g, energy E, boundary-only network, cut formula | Designer construction prompted by recorded equalities; proved from native equations |
| Prior recognition of linear response, reciprocity, elimination, energy identities | Designer knowledge, explicitly exposed; exact proofs supplied |
| Selecting edges 9 and 10, controls 0 and 11, fixed boundary 2, scale 6958 | Designer choice; not an exhaustive best-feature search |
| Endpoint-height convention, action cards, pair strips, control axes, clipping and resolution rule | Designer drawing and reader conventions, with exact recipes and scope |
| Independent native solver, pair/triple/rational/changed-law checks | Separate software checker; no source evaluator imported |
| SVG reader and symbolic/staged comparator replays | Applying designer; checked against independently generated native certificates |

The unsuccessful mathematical candidate is A's output-set-only compression. The unsuccessful drawing candidate is using the full-range B panel to distinguish P under the stated separation rule. The clipping exception and CSS correction are implementation issues, not retrospectively invented mathematical failures.

## 8. Evaluation counts, code, and reproducibility

The first applying-designer work and first independent checking used:

| Role | A entry projections | A additions | A multiplications | Complete B evaluations |
|---|---:|---:|---:|---:|
| Applying designer: initial native survey | 16 | 256 | 256 | 64 |
| Independent checker: literal table validation | 16 | 256 | 256 | 64 |
| Independent checker: consequence audit | 16 | 0 | 3006 | 80 |
| Independent checker: final task supplement | 0 | 0 | 5 | 2 |
| Total before final replay | 48 | 512 | 3523 | 210 |

Thus 4,035 A binary-operation evaluations and 210 B evaluations were performed in these phases; 48 standalone projections bring the complete top-level native-call count to 4,293. Internal helper calls within one native operation are not counted as extra complete evaluations. The final all-in-one replay repeats this amount and is charged separately in `costs.json`; it does not retroactively alter the chronological discovery record. Counts from the source author's preparation and root's additional audits are separate, not known to the applying designer before sealing, and are not assigned zero.

The recorded non-native work includes 2,304 recombination comparisons, 15 reciprocity comparisons, action construction on the three nonzero pairs for all 16 matrices, all mathematical proofs above, six final SVGs and one rejected draft, a detail panel, symbolic/staged replay code, and actual SVG recovery. `costs.json` gives script line counts and exact checked reading counts. Human-equivalent designer invention/proof/layout effort is unmeasured, not zero. Source selection and author preparation remain part of the larger trial even though the applying designer did not perform them.

Run from any extracted location:

```text
python run_all.py
```

The entry point verifies source-copy hashes, reruns literal probing, observed comparisons, reader/figure construction, independent native checks, and SVG-reader/comparator checks, then writes `replay-report.json` and `costs.json`. No third-party Python packages are required. If Inkscape is installed, `python run_all.py --render` also refreshes PNG previews; the exact SVGs remain the authoritative figure deliverables. `python run_all.py --verify-seal` checks the preserved proposal manifest without regenerating outputs.

The supplied independent checker constructs B's full 12-equation system and uses forward elimination/back substitution. The author's evaluator instead uses a six-interior-variable Gauss–Jordan solve. The independent checker never imports or executes the author's evaluator. Residuals, positivity, and boundary paths support uniqueness; enumerated certificates and proofs support every claimed extension.

## 9. Limit of the positive result

This handoff demonstrates two actual first-source applications of one frozen source-independent procedure, with different constructed mathematics and graphical readings. A uses a finite action and adjacent compatibility; B uses a rational response map, weighted pair construction, and affine control loci. Both source-to-question transitions, all imported mathematical ideas, and all drawing conventions are exposed.

The protocol does not guarantee that an arbitrary admitted source has a worthwhile question within budget. The designer's mathematical choices are not consequences of an exhaustive source-independent search. The supplied figures establish the correctness of specified software-readable operations. They do not establish that an unaided human would notice the motivating patterns or prefer these figures.
