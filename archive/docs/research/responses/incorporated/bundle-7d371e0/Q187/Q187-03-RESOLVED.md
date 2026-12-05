# Q187-03 — Derive the inspections from native laws and a purpose

## 1. Result and entry boundary

The constructive principle is: **use the native purpose to determine what may still be chosen; combine native requirements to eliminate those choices; inspect the surviving expressions; draw their exact permitted conjunction and retain a native witness or obstruction reading.**

For finite closed affine laws over real quantities, this principle is complete. It produces a finite sufficient family of inspections, their nonnegative native derivations, a reverse construction of lawful choices, and an exact geometric reading when the purpose varies at most two quantities. The plant application below begins with native equations and a service question. Its weighted inspections, coefficient lists, useful interpretation and figure were absent from the source. The complete executable, frozen guidance, independent source, designer records, reader packet, native baseline and verification evidence are supplied with this response.

This is a conditional construction on an independently recognizable native class. It does not claim a universal discovery algorithm, a unique best picture, a new elimination theorem, an automatic natural-language formalizer, or a finite-pixel comparison for arbitrary real values. Those claims are unnecessary for the decision posed in the request.

### Native scope

The input has finitely many named real quantities and finitely many jointly affine equations or non-strict inequalities with constant rational coefficients. The native purpose asks which values of named request quantities can be attained by choosing the remaining quantities after the request is known. Literal mathematical laws can arrive in ordinary notation. Their source-to-formula transcription and quantified roles are an exposed output of the designer's audit.

Write the request tuple as u and the adjustable tuple as x only after that audit. The exact question is

\[
P(u)\quad\Longleftrightarrow\quad\exists x\;\Phi(x,u).
\]

The algebraic guarantee covers any finite dimension of u. The direct point/interval/plane depiction covers dimension at most two. A two-dimensional section of a higher-dimensional purpose is valid only when that section is the stated purpose. It is not silently substituted for the whole question.

Real-valued choices, fixed rational coefficients and closed affine laws are recognizable before solving the instance. An integer assignment problem, a strict inequality, a parameter multiplied by an adjustable variable, arbitrary nonlinear laws and unspecified quantifier order fall outside this theorem. A native promise over an entire rectangle is answered in the application by combining the derived feasible set with an explicit affine corner argument; the executable does not claim a general alternating-quantifier solver.

### What is supplied in advance

The general mathematical library supplies exact rational arithmetic, positive scaling and addition of inequalities, finite conjunction, existential elimination, substitution and cancellation. The general graphical library supplies labelled positions, order, affine scales, straight level sets, regions and incidence. These are substantial commitments. The method invents neither arithmetic nor all possible visual conventions.

It derives the instance-specific combinations, coefficients, surviving expressions, native supports and permitted sides. The purpose names what the reader wants to decide; it does not provide the decisive affine combinations. A native name for a derived expression, a compact witness formula, a simplification of the full generated list and a page arrangement remain designer contributions unless separately automated and checked.

The frozen guide is [DISCOVERY-GUIDE-FROZEN.md](DISCOVERY-GUIDE-FROZEN.md). The full proof, including degeneracies, coordinate changes and a continuous piecewise-affine witness selection, is [THEORY.md](THEORY.md).

## 2. How the designer reaches a decisive inspection

The procedure begins before an observation alphabet, experiment table or visual medium has been selected.

1. **Audit the native conclusion.** Identify what the request fixes, what may be chosen afterwards, all native units and domains, and the timing policy. Preserve every equality and inequality. Do not add a derived resource total or convenient statistic to the source transcription.
2. **Ask what must cancel.** A native requirement depending on an unchosen quantity cannot yet decide the requested tuple. For one adjustable quantity, collect its lower and upper bounds. A single choice can satisfy them only if every lower bound is at most every upper bound.
3. **Generate every comparison.** Pair every lower bound with every upper bound; positively rescale and add their inequalities so the adjustable coefficient vanishes. Retain every inequality independent of that quantity. Record parent rows, weights and native clause coefficients.
4. **Repeat until only request quantities remain.** These final residuals are the inspections. No list of candidate task-specific weighted sums is needed in advance.
5. **Interpret a distinction.** A failed residual identifies a set of native requirements that cannot be met together. Compare it with an easier account, such as treating separately attainable demands as jointly attainable. A proposed native interpretation must match the actual coefficients and clause support.
6. **Derive the marks from variation.** A one-variable affine residual changes sign at a labelled value. A two-variable residual changes sign across a straight line. Its nonnegative side expresses its necessary condition; intersection expresses their conjunction. Link a decisive boundary to its native cancellation and a passing point to a native witness rule.

This is an actionable proposal rule, not an instruction to find a complete invariant after solving the problem. It generates comparisons even when the designer does not know which will become decisive. Its sufficiency proof below explains why an omitted required pair is a real defect, even if every remaining test has a valid necessity certificate.

## 3. Why the construction is complete

Orient every native clause as a non-strict inequality. An equality gives both orientations. At an elimination stage write

\[
a_i z+r_i(y)\le b_i,
\]

where z is one adjustable quantity and y lists the surviving quantities. If a_i<0 this is a lower bound z≥L_i(y); if a_i>0 it is an upper bound z≤U_i(y). If a_i=0, retain the row unchanged.

For a lower row i and upper row j, multiply row i by a_j>0 and row j by −a_i>0, then add. This gives

\[
a_j r_i(y)-a_i r_j(y)\le a_j b_i-a_i b_j.
\]

The z-coefficient is zero. The inequality is exactly L_i(y)≤U_j(y).

**One-step equivalence.** A value of z satisfying all rows exists if and only if every retained row and every lower/upper comparison holds. Necessity follows because a feasible z lies above every lower bound and below every upper bound. For sufficiency, take the maximum lower bound when one exists. Every upper bound is at least this maximum. If no lower bound exists, take the minimum upper bound when one exists. If neither exists, take zero. These cases exhaust the finite real bounds.

Apply that equivalence once per adjustable quantity. Each stage has finitely many comparisons; with N lower rows, P upper rows and Z independent rows, it forms NP+Z candidates before positive-duplicate removal. The number of adjustable quantities decreases by one. The procedure therefore terminates, although the row count and coefficient bit lengths can grow substantially.

Normalize the original rows as

\[
Ax+Bu\le b.
\]

Every generated final row has a nonnegative rational native multiplier vector λ_j satisfying

\[
\lambda_j^{\mathsf T}A=0,\qquad
c_j^{\mathsf T}=\lambda_j^{\mathsf T}B,\qquad
\beta_j=\lambda_j^{\mathsf T}b.
\]

The construction thus returns inspections g_j(u)=β_j−c_jᵀu such that, for every real request tuple,

\[
\boxed{\quad\exists x\;(Ax+Bu\le b)
\quad\Longleftrightarrow\quad
g_j(u)\ge0\text{ for every generated }j.\quad}
\]

If g_j(u)<0, adding the indicated positively weighted native requirements yields 0≤g_j(u)<0. That is a native obstruction. If all inspections pass, reverse the stored elimination stages using the preceding maximum/minimum rule. Each step reconstructs a choice satisfying the preceding system, so the complete tuple satisfies every original clause. Rational requests produce rational choices. The stored intervals also describe all allowable choices; selecting one endpoint does not assert uniqueness.

An all-zero coefficient row with a negative bound means the native feasible set is empty. A nonnegative constant row is vacuous. One-sided bounds introduce no fictitious opposite bound. Opposite orientations of the same equality remain distinct requirements. Empty systems, unconstrained quantities, projected lines and projected points are covered. The full proof handles all these cases explicitly.

The final family is finite and sufficient. It need not be irredundant, enumerate every valid inequality, identify every facet, or provide a smallest native explanation. Removing a row beyond exact positive duplicates requires a separate implication proof. The implementation retains every pair descriptor even when several candidates normalize to the same retained row.

### Verification must establish both directions

A nonnegative multiplier proves that one inspection is necessary. It cannot establish that the list is sufficient: the decisive row could have been omitted. The verifier reconstructs each stage's sign partitions, every lower/upper pair, every independent carry, positive normalization, duplicate identification and final list. It separately checks every native weighted identity. Its cross-multiplied reconstruction differs from the constructor's unit-coefficient normalization. A passing query is also substituted into the original literal native formulas.

`verify(original_native_input, certificate)` checks the certificate against an external input commitment. `query(certificate, point)` answers the instance embedded in that certificate. Neither call can establish the fidelity of a prose transcription without the clause audit. Informational certificate prose is not treated as a theorem input.

Fourier–Motzkin elimination and nonnegative native infeasibility certificates are established mathematics. The use here is their explicit placement at the native-purpose-to-inspection step, followed by a checked visual reading. Primary sources give the same elimination/projection and certificate foundations: [Cheung, elimination](https://people.math.carleton.ca/~kcheung/math/notes/MATH5801/02/2_1_fourier_motzkin.html), [Cheung, Farkas' lemma](https://people.math.carleton.ca/~kcheung/math/notes/MATH5801/02/2_2_farkas_lemma.html), [Parrilo and Lall, Linear Inequalities and Elimination](https://www.mit.edu/~parrilo/cdc03_workshop/05_linear_elimination_2003_12_07_02_screen.pdf), and [Hooker, Projection, Inference, and Consistency](https://ijcai.org/proceedings/2016/625). The proof above fixes the precise scope used here rather than relying on a theorem name alone.

## 4. What forces the actual arrangement

For two purpose quantities, a mark at (u₁,u₂) denotes that request pair. The zero set of a nonconstant affine residual is a line; its sign is constant on each side. Therefore each generated inspection licenses an exact boundary and an allowed side. Their conjunction licenses intersection of those sides. The plotted relationship is derived from affine variation and logical conjunction.

The axis order, scale, line style and colour are conventions. They carry no additional claim about physical mechanism, Euclidean distance or causal dependence. A boundary label identifies its exact formula. A certificate display aligns contributions of the same native quantities so the adjustable columns cancel and the surviving coefficients explain the boundary. A native witness instruction supplies equipment rates for accepted requests; shading alone does not supply those rates.

The exact theorem is about labelled formulas and their proof. Finite-resolution ink cannot distinguish arbitrary real requests on opposite sides of a boundary at arbitrarily small separation. The reader may use exact rational arithmetic, printed coefficients and labelled incidence. Selected nonincident marks are checked for physical separation. An equality is read as the labelled ideal line or point, not the thickness of its ink.

The independent application has a frozen allowance of at most four A4 landscape main pages and two dictionary/proof pages, visible text at least 10 points, and painted clearance at least 4 mm between distinct nonincident semantic ports. The general algebraic theorem does not imply that every finite affine input fits six pages. General graphic space can depend on the number of generated rows, coefficient labels and proof references; this application must satisfy its fixed allowance by measurement and justified simplification. Unbounded continuation and a finite display crop must be distinguished.

## 5. Independent native application: heat and electricity service

The first independently selected source is [BRIEF.md](trial/source/BRIEF.md). It is an authored exact mathematical plant model; no empirical engineering claim is inferred from its coefficients.

The plant delivers heat H and electricity E. Its boiler supplies heat B; its independent generator supplies electricity T; its cogenerator supplies electricity C and heat 2C. All quantities are real, rates are continuously adjustable, all output is delivered, and the customer chooses the request before the plant chooses its rates. The laws are

\[
H=B+2C,\qquad E=T+C,
\]

\[
0\le B\le6,\qquad0\le T\le3,\qquad0\le C\le3,
\]

\[
B+3T+4C\le F,
\]

initially F=12, then F=11. The source states the units and conversion coefficients. The purpose asks whether the plant can promise every request in H∈[2,6], E∈[1,3], whether (5,10/3) is jointly attainable despite separate attainability, and what promise remains possible after the fuel reduction.

The source does not provide a matrix, retained/eliminated list, derived resource sum, observation vocabulary, projection, medium, legend or answer. Its simultaneous-versus-separate question does supply a useful comparison to test. That contribution belongs to the native purpose and is credited; discovering the comparison itself is not claimed. The weighted tests and their native explanations remain withheld.

The applying designer sealed an audit of five quantity meanings, units, timing roles and nine literal clauses before running the engine or performing substantive elimination. The role assignment is H,E varied and B,T,C chosen after each request. The six lower/upper equipment bounds are preserved individually. H≥0 and E≥0 are derived consequences, not additional premises inserted into the native JSON. The change replaces only the literal fuel constant. See [ROLE-AND-CLAUSE-AUDIT.md](trial/designer/ROLE-AND-CLAUSE-AUDIT.md).

### The decisive inspections and the new native interpretation

The first manual substitution after the audit is

\[
B=H-2C,\qquad T=E-C,\qquad
B+3T+4C=H+3E-C.
\]

The fuel law demands C≥H+3E−F. Nonnegative boiler output demands C≤H/2; nonnegative independent generation demands C≤E. Comparing these bounds generates

\[
\boxed{H+6E\le2F,\qquad H+2E\le F.}
\]

Neither weighted expression was stated in the native source. Their coefficients result from cancelling the adjustable cogeneration rate. They explain why separately attainable heat and electricity need not be attainable together.

Their native identities are especially short:

\[
H+2E=(B+3T+4C)-T\le F,
\]

\[
H+6E=2(B+3T+4C)-B\le2F.
\]

The nonnegative rates T and B supply the inequalities. These are weighted fuel limitations, not an assertion that heat and electricity are interchangeable or that their unweighted sum is the relevant requirement. The exact coefficients retain the native unit conversions.

For F∈{11,12}, the following six inequalities suffice:

\[
\begin{aligned}
H&\ge0,&E&\ge0,\\
H-2E&\le6,&2E-H&\le6,\\
H+2E&\le F,&H+6E&\le2F.
\end{aligned}
\tag{Plant}
\]

The equipment imbalance tests follow from H−2E=B−2T≤6 and 2E−H=2T−B≤6. To prove sufficiency without assuming an omitted row, choose

\[
C=\min(H/2,E),\qquad B=H-2C,\qquad T=E-C.
\tag{Dispatch}
\]

The first four tests ensure the nonnegative rates and B≤6,T≤3. Moreover H+2E≥4C, so C≤F/4≤3. If H≥2E, fuel use is H+2E; if H≤2E, fuel use is H/2+3E. The last two tests bound those respective expressions by F. Every native law therefore holds. This also proves that the simplified figure loses no native feasibility distinction for the two specified fuel supplies.

The dispatch rule is a separately derived compact native witness; the generic executable uses its own backward interval rule and verifies its resulting rates. The construction does not claim that its first generated witness is unique or uses this compact formula.

The original feasible polygon has vertices

\[
(0,0),(6,0),(9,3/2),(6,3),(3/2,15/4),(0,3).
\]

After the fuel reduction they are

\[
(0,0),(6,0),(17/2,5/4),(11/2,11/4),(1,7/2),(0,3).
\]

These are exact native request coordinates, not sampled boundary estimates. Their derivation and native checks are reproduced by [verify_trial.py](verify_trial.py).

### Answers to every native question

**Original promise.** Every H∈[2,6], E∈[1,3] passes (Plant) with F=12. The imbalance expressions are at most 4. The two fuel expressions are at most 12 and 24, respectively. Formula (Dispatch) supplies equipment rates for every real point of the promised rectangle. This covers its continuum, including endpoints, without enumerating it.

**Simultaneous request.** At H=5,E=10/3, the second fuel inspection gives H+6E=25>24. Its native identity proves infeasibility. Yet H=5 is attainable with (B,T,C)=(5,0,0), giving E=0 and fuel use 5. Electricity E=10/3 is attainable with (B,T,C)=(0,3,1/3), giving H=2/3 and fuel use 31/3. These are different operating conditions. A depiction retaining only separate attainable ranges would incorrectly accept their simultaneous pairing.

**Reduced fuel.** The old promise fails at (H,E)=(6,3), since H+2E=12>11. Keeping H∈[2,6] and the lower electricity endpoint 1, the largest upper electricity endpoint is 5/2. Every point of [2,6]×[1,5/2] passes (Plant): its fuel expressions are at most 11 and 21≤22, and its equipment imbalance tests also pass. Formula (Dispatch) gives all native witnesses. Any larger endpoint e permits the request (6,e), whose H+2E=6+2e exceeds 11. This proves both feasibility and optimality of the repaired promise.

### What changes in the drawing

The heat and electricity axes retain their meanings. The two fuel boundaries move from H+2E=12 and H+6E=24 to H+2E=11 and H+6E=22. The equipment imbalance boundaries retain their equations. The promised rectangle must be compared with the new intersection; retaining its old acceptance would lose the changed fuel distinction.

The complete engine is rerun, rather than assuming that the previously simplified list remains sufficient. For the unchanged source it generates 16 final rows from 34 lower/upper pairs and 14 independent carries. For the changed source it generates 20 final rows from 38 pairs and 14 carries. The differing counts arise from bound-dependent positive-duplicate coincidences. The six-row presentation has its own sufficiency proof for both supplied fuel values.

## 6. Changes of purpose and genuinely missing information

The completed additional figures and exact code are in [CONTROLS.md](controls/CONTROLS.md) and [Q187-03-controls.pdf](controls/Q187-03-controls.pdf). They are authored controls, not independent discovery evidence.

**One setting for two requests.** For native real requests u,v∈[0,4], tolerance ε, and a setting t∈[0,4], the law is |t−d|≤ε for each served demand d. Independent retuning permits every pair: choose t₁=u,t₂=v. Requiring one common setting instead generates |u−v|≤2ε by cancelling t between the two demand inequalities. The exact depiction changes from a square to a diagonal band. The pair (1/2,7/2) distinguishes the policies at ε=1. Reducing ε to 1/2 moves the two band boundaries and makes (1,5/2) infeasible. The bound-comparison proof and a native witness for every accepted pair are supplied.

**Same verbal purpose, two admissible timing policies.** With laws 0≤d,t≤1 and t=d, “handle every demand” alone does not identify whether the setting may depend on the revealed demand. Under ∀d∃t the purpose succeeds by t(d)=d. Under ∃t∀d it fails because demands 0 and 1 force contradictory settings. The same diagonal relation is drawn with separate vertical demand readings for the first policy and one horizontal fixed-setting reading for the second. The attainable clarification is whether demand is known before setting. The additional resource is permission to observe demand and then choose the setting. Both branches are fully depicted and resolved; no arbitrary policy choice is concealed.

**An omitted test becomes decisive after a bound change.** For real adjustable x and varied p, take x≥p,x≤a,x≤2. The full inspections are p≤a and p≤2. With a=1 the second is redundant. Changing a to 3 while updating only the retained first inspection falsely accepts p=5/2. The second native bound is now decisive. The repair is to rerun the full construction or revalidate the earlier implication proof. Reusing raw cancellation weights under fixed coefficients is valid; reusing a bound-specific pruning argument without checking its changed premise is not.

**Supplied matching control.** The worker and job degree lists are equal in the two sources from the request. In the first source w₁ and w₂ both require job a; in the second, (a,b,c,d) is a permitted bijective assignment in worker order. The drawings retain every permitted edge, highlight the obstruction or assignment, and distinguish edge crossings from incidence. The direct checker enumerates all 24 job permutations for each source. The request supplied the decisive joint-neighborhood idea, so this control receives no discovery credit. A conventional bipartite drawing of the full permission relation is already adequate and is treated as a strong baseline. The continuous affine engine is not used to assume integer matching semantics.

## 7. Relation to the earlier project work

The prior [Q187-02 package](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/research/responses/pending/Q187-02-complete.zip) starts after actions and observations have been declared. Its predictive quotient and independent-coordinate tests settle a different entry boundary. Here there is no action/observation table; the native quantified feasibility purpose determines which coefficients must cancel, and the surviving tests are constructed before a diagram is selected.

The repository's [native readings guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/toolkit/inventing-readings-and-actions.md) already derives substantive tests in specified families, including residue thresholds for packet reachability. It does not merely redraw supplied answers. The present construction adds a complete affine existential scope and an executed native-source-to-inspection handoff; it does not claim earlier family-specific constructions derive nothing. The [auxiliary construction guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/domain-problems/discovering-auxiliary-objects.md) searches within declared witness and reader languages. This response makes its own general cancellation and graphical libraries equally explicit while deriving the task-specific observation coefficients.

Copies of the two referenced Markdown sources at revision `28d9e1b` are retained under `references/`. Their role here is to identify the exact earlier entry boundaries and avoid claiming historical or project novelty that the evidence does not establish.

## 8. Executed independent handoffs and the fresh reading

The independence claim is procedural separation between software agents with explicit input restrictions. It is not cryptographic isolation or a human experiment. The source author deliberately authored the first case and kept it; no unsuccessful source was replaced. The source author received only the native-source contract, not the guide, engine or intended inspections. Its private explanation was withheld until the applying designer's proposal, figures and answers were sealed.

The applying designer received the frozen guide, generic engine documentation and public native brief. It did not receive the source author's explanation, root-authored controls, theorem draft or ordinary-native baseline. Its worklog records the first separate-range rival, the first native witnesses, the first substitutions, the generated comparisons, failed single-inspection alternatives, added native meanings, simplification proofs and drawing decisions.

The recorded order below uses New York time on December 5, 2026 (EST). The exact audit records retain UTC timestamps and SHA-256 commitments.

| Event | Time | Evidence |
|---|---:|---|
| General guide frozen before source selection | 13:11:19 | `evidence/guide-freeze.json` |
| First independently authored source sealed | 13:18:56 | `evidence/source-freeze.json` |
| Corrected generic engine and designer inputs frozen | 13:20:49 | `evidence/designer-handoff-freeze.json` |
| Designer's native role/clause audit sealed before construction | 13:22:20 | `trial/designer/preconstruction-seal.json` |
| Independent ordinary-native baseline sealed | 13:32:40 | `trial/native-baseline/SEAL.json` |
| Designer proposal, reader and separate answers sealed | 13:37:08 | `trial/designer/designer-seal.json` |
| Source author's private explanation opened | 13:37:51 | `evidence/private-reveal.json` |
| Fresh reader's first visual readings recorded | 13:37:57 | `trial/fresh-reader/FIRST-READINGS.md` |
| Fresh reader's first submitted answers sealed | 13:43:24 | `trial/fresh-reader/reader-seal.json` |

The fresh reader received only the public native brief, the five-page [reader-packet.pdf](trial/designer/reader-packet.pdf), its [reader-legend.md](trial/designer/reader-legend.md), and the five raster renderings of those pages. It did not receive the producer's selected answers, proof scripts, certificates, worklog, baseline or private source notes. The packet supplies general decoding and native reconstruction rules, but omits selected yes/no answers, selected marginal equipment triples and the optimal changed endpoint.

The reader visually inspected all five pages, recorded its first readings before arithmetic, and then used exact residuals and the printed native lift. No initial conclusion changed, and no unreadable content or unresolved ambiguity was reported. Its complete response is [READER-ANSWERS.md](trial/fresh-reader/READER-ANSWERS.md).

| Native conclusion recovered | Marks and exact reading | Result |
|---|---|---|
| Original full promise | Dotted P on the original map; minima of R1–R6 are (2,1,2,2,0,0). | Every real request in the rectangle is feasible. |
| Simultaneous (5,10/3) | Open Q above the R6 side; R6=−1. | Infeasible, with native contradiction H+6E=25>24. |
| Heat 5 with some nonnegative electricity | Accepted point (5,0), then the printed lift. | Rates (B,T,C)=(5,0,0), fuel 5. |
| Electricity 10/3 with some nonnegative heat | Accepted point (2,10/3), then the printed lift. | Rates (0,7/3,1), fuel 11. |
| Old promise after fuel reduction | Old P crosses R5; request (6,3) has R5=−1. | Infeasible under the changed law. |
| Largest changed upper endpoint | R5 at H=6; repaired rectangle minima (2,1,2,3,0,1). | Endpoint 5/2 is attained; every larger endpoint violates R5. |

The reader's electric marginal witness differs from the producer's first marginal witness and from the ordinary-native baseline's selected witness. They are all valid native equipment choices. Validation checks the native laws and requested delivery, rather than demanding equality to one answer-key triple.

[verify_reader.py](verify_reader.py) checks the sealed input/output hashes, all 72 recorded point residuals, ten native witnesses against all nine atomic native clauses, eighteen rectangle extrema, the requested marginal values, and the exact coefficient −2 in the all-larger-endpoint obstruction. Every check passed. The affine minimum and native-lift proofs establish the continuum claims; finite point checks are not substituted for those proofs. Results are in [fresh-reader-verification.json](evidence/fresh-reader-verification.json).

### Actual reading costs

The reader records five visual page inspections, one standalone-legend inspection, four transitions within the PDF sequence and six transitions when the brief and separate legend are included. It then calculates from its transcribed rules without reopening page images. The final mathematical record has twelve point readings, 72 point-side tests, eighteen rectangle endpoint-minimum calculations, ten native lifts and three obstruction arguments.

The 24 coordinate charges include reused endpoint coordinates; they are not asserted to be 24 distinct glyph readings. A reader native-check unit groups each two-sided equipment interval as one check, so its sixty finite native checks equal ninety atomic equality/inequality checks in the independent verifier. The two admitted rectangles also receive twelve explicitly stated universal native obligations.

The arithmetic script was executed twice during preparation. The historical ledger charges both executions: 144 point-side tests, 36 rectangle-minimum calculations, twenty native lifts and 120 grouped finite native checks. Repeated calculation did not entail repeated visual page inspection. These are declared operation units, not Python bytecode counts, human timing or a comparative usability result.

## 9. Baselines and complete cost accounting

The full comparison is [BASELINES.md](BASELINES.md), with the independent native solution, actual minimal given-inspection renderer, matched complete-packet regeneration and conventional diagrams.

| Route | Starting information and work charged | Native and graphical endpoint |
|---|---|---|
| Ordinary native reasoning | Public brief only; two substitutions, seven C bounds, a monotonicity argument, native coefficient identities, sufficiency, dispatch, geometry and annotations. | The same six-row region and all native answers; five-page annotated conventional depiction. |
| Frozen cancellation guide and engine | Same brief plus the declared general rule; role/clause audit, 72 lower/upper pairs, 28 carries, all provenance, native interpretation, simplification and rendering. | A generated sufficient family, six justified displayed rows, native witnesses/obstructions and the five-page answer-hidden reader. |
| Generator supplied with winning inspections | The six tests, axes, native meaning, witness/proof and any query annotations are prepared inputs. | Correct plots; given the full prepared geometry/text, the unchanged builder regenerates the identical complete reader. |
| Strong conventional diagram | The native analyst derives and pays for the exact attainable region, slices, rectangles and witness dictionary. | Mathematically equal in scope and correctness; it has additional selected-answer annotations. |

The source-specific native argument is shorter than enumerating every general elimination pair. It is credited at full strength. The generated route is not claimed faster, historically novel or cognitively superior. Its achievement is the explicit complete rule connecting native affine feasibility to inspections before the winning observation vocabulary is supplied.

The engine produces 100 candidates across the two sources, with seventeen duplicate outcomes. The designer's six-row simplification examines 216 single-row and 540 two-row implication candidates and checks 36 exact implications plus twelve displayed-row native certificates. That preparation, the source-to-JSON translation, native naming and witness invention are not free. The complete original and changed certificate files are 48,601 and 53,914 bytes.

The final answer-hidden packet has 235 text placements and 138 vector primitives, including grids, ticks and page rules. It uses three A4 landscape main pages plus two dictionary/proof pages. Its measured minimum type is 10 pt; the minimum distinct nonincident request-port gap is 12.7793 mm. The additional minimum point-to-nonincident admissibility/promise-boundary gap is 4.5543 mm.

The independent conventional packet also uses three main and two proof pages. It records 172 text placements, 87 line records, thirteen polygons and 38 circle records, with minimum type 10.2047 pt and minimum distinct request-port gap 4.95 mm. Its chosen annotations differ. These are resource measurements, not a ranking by attention or ease of understanding.

The minimal renderer supplied with six inspections performs 56 edge-side tests and eight exact line intersections per map. It omits several purpose annotations and full printed proof pages, so its small build time is not compared with complete discovery and packet production. The matched-output baseline instead regenerates the same full reader from its already supplied geometry and text. The portable audit checks the rebuilt visible output. All winning inputs remain charged to whoever derived them.

## 10. Verification, repaired defects and the exact remaining boundary

The independent engine audit passed 98 recorded checks on the final implementation: 97 required checks and one informational schema/prose observation. Its separate exact comparator uses nonnegative-basis enumeration rather than the constructor's elimination rule. It checked 72 models at five rational queries each: 360 decisions, comprising 181 accepted and 179 rejected queries. Every accepted witness and every rejected nonnegative native combination was checked. The audit also covers 235 source normalizations, 23 certificate mutations, empty and one-sided systems, equality degeneracies, a 6,001-digit integer and a boundary separation of 10⁻⁵⁰⁰⁰. The shipped self-test separately checks 216 bounded-polytope decisions. See [engine-independent-audit.md](evidence/engine-independent-audit.md).

The first audit found seven lexical grammar defects: Python comments, Unicode-normalized identifier aliases, a backslash continuation and non-ASCII whitespace could be accepted outside the declared expression grammar. They were repaired before the independent designer received the engine. The corrected parser rejects unsupported characters before whitespace trimming and AST parsing; structural count/index type aliases were also closed. The frozen mathematical guide did not change. The before-repair implementation and failing results remain explicit historical audit evidence, not the supported executable.

The source author's independent native vertex calculation, the ordinary-native baseline's separate projection, the designer's exact positive certificates and the root's direct native interval calculation all agree. The root check covers 474 rational native decisions and 216 compact-region vertex/inspection implications, in addition to the all-real proofs. The source author's private derivation was opened only after the designer seal. Its first selected source and fixed changed-law questions remained unchanged.

The authored controls pass 867 square/band decisions and the supplied matching permutation checks. A separate challenge adds 259 direct native decisions, including values outside the plotted square and exact boundaries. Actual SVG geometry and rendered PDF typography were inspected. One ambiguous matching caption was repaired to specify permitted edges; all native edge sets were already correct. Designer layout failures, including a proof-column overflow and two wording/separation defects, were corrected and retained in the worklog before sealing.

The sealed fresh reader recovered every requested conclusion with valid native witnesses and obstructions. The final delivery audit verifies the committed bytes, serialized drawing geometry, native coordinate maps and relocated rebuilds without modifying those sealed originals. The audit records and reproduction commands are supplied with the package.

The exact limits are settled rather than left as unnamed promises:

- The general guarantee is closed jointly affine existential feasibility over real quantities with rational coefficients. It does not cover arbitrary nonlinear or integer inputs, strict inequalities or arbitrary choice timing.
- The compact six-row plant presentation is proved for the two requested fuel supplies. A different fuel value requires the full native construction or another simplification proof. For example, at F=13 the pair (13/2,13/4) passes those six rows but needs C≥13/4>3; the native cogenerator cap cannot then be omitted.
- The general construction returns a sufficient finite family, not a minimal set, a unique concept name or a unique best picture.
- Exact all-real semantics reside in the formulas and proofs. Finite marks support the declared readings; they do not decide arbitrarily close real comparisons by eyesight alone.
- The six-page allowance is verified for this independently supplied application. It is not a universal page bound for arbitrarily large affine systems.
- The executed handoffs establish software-agent information separation and successful exact reading. Human speed, human accuracy and comparative usability were not measured.

Within that declared native scope and the request's permitted conditional form, the construction supplies the missing inspection step, its proof, an independently executed application, the actual native reading, changed-law and changed-purpose repairs, both ambiguous-policy branches, and fair complete baselines.
