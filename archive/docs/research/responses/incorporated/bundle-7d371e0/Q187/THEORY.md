# Native-purpose inspection theorem: eliminate what the purpose leaves free to choose

## 1. Claim and independently recognizable native scope

This is a complete conditional construction for a static native subject whose laws are a finite conjunction of closed affine equalities and inequalities over real-valued quantities, with rational coefficients in declared native units. The native purpose asks which values of some named quantities permit choices of the remaining quantities that satisfy every law. The extension of such a subject can be uncountable. No enumeration of its native realizations or its possible inspections is required.

The purpose determines the quantifier boundary. Write the quantities whose values the question varies as \(u\in\mathbb R^d\), and those that may be chosen to accommodate a given \(u\) as \(x\in\mathbb R^m\). The exact question is

\[
P(u)\quad\Longleftrightarrow\quad \exists x\;\Phi(x,u).
\tag{1}
\]

The subject need not arrive as a matrix. It can arrive as named native laws with literal formulas. The applying designer must identify the quantified roles from the purpose, preserve the clauses and their native meanings, and justify the role assignment. Generic coefficient extraction then compiles each clause to affine arithmetic. An equality is equivalent to its two oriented inequalities; a greater-than-or-equal clause reverses direction by multiplying both sides by −1. Each resulting row records the originating clause and the exact algebraic transformation. This is a translation to be exposed and checked, not an uncharged subject adapter.

No projected inequality, useful weighted sum, family of inspections, latent coordinate, candidate concept, or preferred graphical medium is an input. What is supplied by the general mathematical library is the rule that nonnegative combinations of valid inequalities remain valid. The construction derives which combinations cancel the existential quantities and which exact expressions remain. That advance commitment is sufficient for the native scope in (1); it is not claimed sufficient for every mathematical purpose.

The algebraic guarantee admits every finite \(d\). The simplest fully specified geometric realization below uses \(d\le2\). This dimension restriction refers to the quantities explicitly varied by the native purpose, not to a diagram selected after its success is known. A projection to two coordinates when the purpose varies more quantities must state what the additional existential quantifiers mean; it is not a faithful display of the original larger tuple.

The scope excludes strict inequalities, integrality restrictions, variable-by-variable products, division by a variable, arbitrary disjunctions and unspecified quantifier order. A theorem for one of those extensions would be additional work. In particular, interpreting an integer quantity as a divisible real quantity would change the native question.

## 2. Why the purpose suggests the inspections

Suppose a native law gives an upper bound on an adjustable quantity \(z\), while another gives a lower bound. A necessary condition for accommodating a proposed native input is that the lower bound not exceed the upper bound. This comparison can be useful even when neither original bound can be evaluated without choosing \(z\). It removes that choice and reveals a constraint on the quantities that remain.

This supplies specific actions for a designer before the answer is known:

1. Ask which native quantities are still to be chosen for the purpose, rather than selecting observations to preserve.
2. For one such quantity, collect every native or previously derived lower and upper bound. Compare every lower bound with every upper bound. Carry forward each law independent of that quantity.
3. Record which clauses and positive weights produce each comparison. Do not suppress a comparison because it seems visually inconvenient.
4. Repeat until no chosen quantity remains. The remaining expressions are the proposed inspections of the native inputs.
5. A negative inspection is a native obstruction. Expand its recorded weights to explain which original laws cannot jointly hold. If every inspection passes, reconstruct a native choice by reversing the interval comparisons.
6. Look for a compact native description of a generated expression only after it has a precise definition. A name such as a total requirement, balance, reserve or joint deficit is an additional interpretation unless the native specification already named that quantity.

The rival displaced by a new inspection is concrete: the earlier account treated some lower and upper requirements as independently satisfiable, but their derived comparison says they cannot coexist. A designer can recognize a wrong proposal in two different ways. A purported necessary inspection is wrong if its claimed weighted identity or sign preservation fails. A family of individually valid inspections can still be insufficient if a required lower/upper comparison was omitted. Both directions must be checked.

This is stronger than an instruction to find a complete invariant. It specifies a terminating sequence of native algebraic operations that produces the tests and their exact coefficients. It also does not hide the general cancellation language: that language is the declared constructive hypothesis, and the theorem below proves its completeness for (1).

## 3. One elimination step, including all sign cases

After orienting and compiling the clauses, write the system as

\[
a_i z+r_i(y)\le b_i\qquad(i\in I),
\tag{2}
\]

where \(y\) lists every quantity other than \(z\), \(a_i,b_i\in\mathbb Q\), and \(r_i\) is linear in \(y\). Constants have been moved to the right-hand side. Partition the rows by \(a_i<0\), \(a_i>0\), and \(a_i=0\).

A row with \(a_i<0\) is the lower bound

\[
z\ge L_i(y):=\frac{b_i-r_i(y)}{a_i}.
\]

A row with \(a_j>0\) is the upper bound

\[
z\le U_j(y):=\frac{b_j-r_j(y)}{a_j}.
\]

For each lower row \(i\) and upper row \(j\), form the inequality

\[
a_jr_i(y)-a_ir_j(y)
\le a_jb_i-a_ib_j.
\tag{3}
\]

It is exactly the sum of the lower row multiplied by \(a_j>0\) and the upper row multiplied by \(-a_i>0\). Its \(z\)-coefficient is zero. It is also exactly the comparison \(L_i(y)\le U_j(y)\). Carry every zero-coefficient row \(r_i(y)\le b_i\).

**Elimination lemma.** For each fixed real \(y\), there exists a real \(z\) satisfying (2) if and only if \(y\) satisfies all the carried rows and every comparison (3).

**Proof of necessity.** Any acceptable \(z\) is at least every lower bound and at most every upper bound, so every lower bound is at most every upper bound. The rows independent of \(z\) also hold. Equivalently, each comparison is a nonnegative combination of true source inequalities.

**Proof of sufficiency.** If lower bounds exist, let \(L\) be their finite maximum. If upper bounds exist, let \(U\) be their finite minimum. When both exist, all pair comparisons give \(L\le U\); hence any \(z\in[L,U]\) satisfies every bound. With lower bounds alone, choose \(z\ge L\). With upper bounds alone, choose \(z\le U\). With neither kind, choose any real \(z\). The carried rows already hold by assumption. These exhaust the possibilities. □

The frozen deterministic choice, used by the implementation, takes the greatest lower bound if one exists, otherwise the least upper bound if one exists, otherwise zero:

\[
z=\begin{cases}
L,&L\text{ exists},\\
U,&L\text{ does not exist and }U\text{ exists},\\
0,&\text{otherwise}.
\end{cases}
\tag{4}
\]

When both finite bounds exist, \(L\le U\) guarantees that the first choice also respects every upper bound. This rule covers one-sided and unconstrained intervals. It is a feasible choice rule, not an optimization claim.

## 4. Complete native-to-inspection theorem

Orient the original laws as

\[
A x+B u\le b,
\tag{5}
\]

where each row denotes one oriented native clause. Let there be \(r\) such rows. Maintain, for every derived row, a vector \(\lambda\in\mathbb Q^r_{\ge0}\) stating its exact nonnegative combination of the original oriented rows. The initial vector is a unit vector. A positive weighted sum of two rows carries the same positive weighted sum of their certificate vectors. Positive normalization scales the certificate by the same factor.

Eliminate each coordinate of \(x\) using the previous lemma. A fixed order taken from the native quantity declaration prevents a successful instance from retrospectively determining the guidance. Other orders are valid and can have different costs.

**Theorem 1 (generated sufficient inspections with native explanations).** This finite construction returns a finite list of pairs \((c_j,\beta_j)\), with nonnegative rational vectors \(\lambda_j\), satisfying

\[
\lambda_j^{\mathsf T}A=0,
\qquad c_j^{\mathsf T}=\lambda_j^{\mathsf T}B,
\qquad\beta_j=\lambda_j^{\mathsf T}b,
\tag{6}
\]

and, for every real \(u\),

\[
\exists x\;(Ax+Bu\le b)
\quad\Longleftrightarrow\quad
\forall j,\quad
g_j(u):=\beta_j-c_j^{\mathsf T}u\ge0.
\tag{7}
\]

If some \(g_j(u)<0\), its recorded vector gives a native contradiction

\[
0\le\lambda_j^{\mathsf T}(b-Bu)=g_j(u)<0.
\tag{8}
\]

If all tests pass, reverse interval lifting constructs a native \(x\). If \(u\) is rational, the constructed \(x\) is rational.

**Proof.** There are finitely many rows initially. Each elimination carries finitely many rows and forms finitely many lower/upper comparisons, then removes one existential coordinate. Thus the procedure terminates after exactly \(m\) elimination stages. The elimination lemma gives an equivalence at every stage for every assignment to its remaining coordinates. Composing those equivalences proves (7), without enumerating assignments.

The certificate identity follows by induction over row generation. The unit-vector certificate is correct initially. Every carry preserves its identity. A positive weighted sum preserves nonnegativity of the certificate entries and the corresponding equality of coefficient vectors and bounds. Positive normalization preserves it as well. When no \(x\)-coordinate remains, the identities give (6). Summing true native inequalities with those nonnegative weights proves (8) impossible whenever a native realization exists.

For the converse with a witness, start from the given \(u\) satisfying the last system. At the last eliminated variable, apply (4) to the preceding stage's bounds. The elimination lemma proves that this extends the assignment to satisfy that preceding system. Repeat in reverse order. The final assignment satisfies every original oriented inequality, hence every original equality and inequality. All coefficients and all arithmetic operations are rational; maxima and minima select members of finite rational sets. Therefore rational \(u\) produces rational \(x\). □

The theorem returns a **finite sufficient family**, not all valid inspections, not all extreme rays of a certificate cone, and not necessarily the facet inequalities of the projected set. The certificate of one final row is one valid explanation; it need not be the only explanation or the smallest one.

### Constructive witness family

For fixed sign partitions and elimination order, the backward formulas use only rational affine expressions, finite maximum, finite minimum, and the fixed choice of bound in (4). On their feasible domain these define a continuous piecewise-affine function \(s(u)\) with rational coefficients on each piece, satisfying

\[
A s(u)+Bu\le b.
\tag{9}
\]

To justify the additional claim, each bound is affine in the surviving variables. Finite maxima and minima of continuous piecewise-affine functions are continuous and piecewise affine. At each stage, the existence of lower or upper rows is fixed by their coefficients, not by the input values. Formula (4) therefore selects one fixed case: the finite maximum, the finite minimum, or zero. Induction through backward substitution proves the claim. The number of pieces may be large and no small formula is promised.

The section chooses one native realization. It does not assert that all native realizations are identical or recover every possible choice. If the intended purpose is to enumerate all admissible \(x\), preserve and read the full successive interval relations instead of replacing them by the single choice in (4).

### Exact edge cases

* **No laws:** all \(u\) are feasible; choose every unconstrained coordinate as zero.
* **No chosen quantities:** the generated inspections are the native inequalities themselves, up to recorded orientation, normalization and positive duplicates. The method has not invented an unnecessary hidden operation.
* **No varied quantities:** the final inspections are constant inequalities. All pass exactly when the original subject has a native realization; backward lifting still provides it.
* **An irrelevant chosen quantity:** every row is independent of it. Carry the rows and choose that quantity as zero during lifting.
* **One-sided bounds:** the elimination makes no pair comparison for the missing side. This is correct because a real number can satisfy any finite family of lower bounds alone or upper bounds alone.
* **Constant rows:** \(0\le\beta\) with \(\beta\ge0\) is always true; with \(\beta<0\) it certifies an empty feasible set. The implementation can retain both kinds. A zero residual is not the boundary of an ordinary line.
* **Equalities:** the two opposite inequalities are both semantically necessary. Their graphical coincidence must not be mistaken for duplicate constraints; together they may force a line or a point.
* **Empty or lower-dimensional feasible sets:** the theorem still holds. A drawing must not infer nonempty area merely because it uses a filled-region convention in other cases.

## 5. Normalization, duplicate removal and verification

Multiplying an inequality by a positive rational preserves its solution set. Converting a coefficient vector and its bound to primitive integer entries is therefore valid only when the scaling factor is positive. Reversing all signs does not preserve the same oriented halfspace.

Two rows can be merged when their full coefficient-and-bound tuples agree after positive normalization. Retaining one certificate is sufficient for (7). Coincident zero loci with opposite allowed sides are not duplicates. Rows with proportional variable coefficients but different bounds are not automatically duplicates.

Arbitrary redundancy removal is unnecessary for the theorem. If it is used for presentation, keep a checkable implication proof or preserve the complete family in the dictionary and explicitly state which rows are being suppressed. Do not call every returned line a facet or claim an irredundant observation language without proving that stronger property.

A verifier must check more than the nonnegative certificate of each printed test. Those certificates establish necessity but cannot detect an omitted needed test. A complete verification reconstitutes every stage from the preceding stage: its lower, upper and zero-coefficient partitions; every lower/upper comparison; every carried row; the exact positive normalization; and the complete deduplicated result set. An independent implementation can use cross multiplication in (3) while the constructor divides coefficients to −1 and +1 before adding. It must also verify the native row-compilation provenance and the backward witness against the original literal formulas.

This distinguishes a verified proposal mechanism from a final explanation supplied after a result is already known. The record should expose the comparisons made and why each new inspection was generated, including comparisons that simplify to tautologies or duplicate other rows.

## 6. Why this algebra licenses the graphical arrangement

### Two native purpose quantities

Suppose \(d=2\). A point in the drawing denotes one exact pair \((u_1,u_2)\) of native purpose quantities. Choose declared scales and origins, giving an invertible affine map

\[
p=M u+t\qquad(M\in\mathbb R^{2\times2}\text{ invertible}).
\tag{10}
\]

The scales are a production decision, with units stated. They are not evidence for a native relationship.

For a nonconstant generated inspection \(g_j(u)=\beta_j-c_j^{\mathsf T}u\), its zero set is a line. Equal residual values have parallel level lines. In drawing coordinates the boundary is

\[
(M^{-\mathsf T}c_j)^{\mathsf T}(p-t)=\beta_j.
\tag{11}
\]

The side of the line on which the residual is nonnegative is the native-allowed side. Thus affine variation supplies the line and its orientation. Conjunction in (7) supplies intersection of the allowed sides. No task-specific legend relating an unknown concept to a prechosen line is needed: the line is the zero locus of an expression the method has just generated, and its two sides are the signs of that expression.

Print an exact equation or an inspection ID at each decisive boundary, with a dictionary giving its coefficient vector and native certificate. A reader locates the native point, identifies a failed side if there is one, and follows that inspection's certificate to the relevant native laws. Equation (8) gives the original obstruction through those marked relations. For a feasible point, the backward bound relations give a native witness. A rendering need not pretend that feasible witnesses are recovered by area shading alone.

The construction of a polygon or region is the mathematical result, not an assertion that every drawing must use a polygon. A designer can choose a number line for one varying quantity, a two-dimensional arrangement for two, or a separate proof display for a constant contradiction. A familiar flow or mechanism depiction can be retained beside the derived inspection display when it supplies native context; it cannot substitute for an omitted joint constraint.

### The explanation behind a boundary

A boundary can be linked to a finite cancellation display: label each participating native inequality, its nonnegative weight, and the resulting coefficients of each chosen quantity. Matching positive and negative coefficients cancel exactly. The remaining weighted native purpose quantities and constant bound are the printed inspection. This gives a reading of why the boundary is a necessary native limitation, rather than an unexplained line fitted to sampled outcomes.

The cancellation display may be a compact aligned equation or a diagram of signed contributions. Its marks must denote the actual coefficients and additions. Any visual length convention must use a stated scale and cannot treat unequal-dimensional physical units as directly comparable; native unit conversions belong in the recorded formulas.

### Degeneracies and clipping

Positive proportional duplicates may be drawn once with alternative certificates indexed in the dictionary. Opposite orientations on the same line remain two constraints and can force exact equality. A permitted segment or point must be labelled as such; thick ink is a glyph for the ideal segment or point, not permission for nearby native parameter values. A constant negative row warrants a globally empty result. A blank bounded viewport alone does not.

If a finite viewport is used, distinguish a native range restriction from a production crop. A native range restriction is another law and is part of (1). A crop shows only \(P\cap W\); it does not establish that \(P\setminus W\) is empty. Unbounded regions need outward continuation marks or a clear statement that the exact inequalities, not the frame, specify their continuation.

### Physical reading guarantee

Finite positive-resolution marks cannot distinguish every pair of arbitrary real values near a boundary by eyesight alone. State the reader's arithmetic and measurement allowances. For exact rational queries, labelled coefficients permit exact sign calculation. For selected visual comparisons, choose and check a positive separation from every nonincident decisive line.

Under (10), the perpendicular physical distance from a point \(u\) to a nonconstant boundary is

\[
\frac{|g_j(u)|}{\|M^{-\mathsf T}c_j\|}.
\tag{12}
\]

This supplies a calculable clearance test after accounting for stroke and query-marker radii. Boundary queries need an exact equality label or a declared incidence reading, not an unqualified visual estimate. Labels, ports, pair intersections, margins and page dimensions must be measured on the completed figures.

The algebraic theorem guarantees finite symbolic output. A fixed number of pages at fixed font and clearance does not follow merely from finiteness. Give a measured instance fit, or a computable drawing resource bound with pagination and exact labels. Do not change a frozen physical budget after choosing the source. For \(d>2\), do not silently replace the full feasible set by a pairwise projection chart.

## 7. Changes of source, purpose and coordinates

### Changed native laws

Rerun the construction from the changed literal clauses and compare the derived inspections and certificates. A previously sufficient observation family can cease to be necessary, cease to be sufficient, or both. The changed source can move a boundary, rotate one, add one, remove one, or change a two-dimensional allowed set into a line, point or empty set. These changes follow from the new equations, not from drawing taste.

A useful special case is a family \(Ax\le h\) with fixed \(A\) and varying right-hand side \(h\). If every raw elimination row is retained, the elimination order is fixed, and normalization does not depend on the right-hand side, the positive combination vectors can be chosen solely from \(A\). They are then a uniformly sufficient finite family of tests \(\lambda_j^{\mathsf T}h\ge0\) for every \(h\in\mathbb R^r\). This follows because every sign partition for an eliminated coordinate depends on its coefficient in \(A\), and the elimination lemma holds for every right-hand side.

Consequently, for \(h=b-Bu\) with fixed \(A,B\), changing only \(b\) shifts those boundaries while preserving their normal directions. This reuse assertion needs the raw sufficient family. Duplicate or tautology removal performed using a particular \(b,B\) can cease to be valid after a change. A safe implementation reruns from native clauses; the current finite construction does so.

### Changed purpose

Changing which quantities may be chosen changes the projection, hence potentially the required inspections. Changing existence to uniqueness or to one fixed decision that must work under every later input changes the quantifiers. An existence diagram is not a certificate for those stronger purposes. Establish the new formula before reusing its observations.

This gives a precise repair rule for an inadequate depiction. If it predicts feasibility at \(u\) but the native fiber is empty, the new elimination supplies a violated inspection and the missing boundary. If it predicts impossibility where a native witness exists, the backward construction supplies that witness and refutes the old exclusion. The complete generated family settles the declared existence purpose. Adding one successful example to a drawing does not settle all remaining fibers.

### Affine coordinate changes and presentation dependence

If the native purpose coordinates are replaced by \(u=Nv+s\) with invertible \(N\), substitute this bijection in every native law. The derived inspection transforms to

\[
g_j(Nv+s)=(\beta_j-c_j^{\mathsf T}s)-(N^{\mathsf T}c_j)^{\mathsf T}v.
\tag{13}
\]

Its zero locus, allowed side and point labels transform together. Thus the native answer is invariant under this exact coordinate change. An invertible affine reparameterization of the chosen quantities also preserves the feasible set of \(u\).

Different elimination orders, redundant source clauses or equivalent source descriptions can yield different sufficient lists and different certificates. If their native realization relations are the same, their projected feasible set is the same. The method establishes semantic invariance of the native answer, not a canonical syntax of explanations or a unique graphical style.

## 8. A genuine information limit: the purpose's decision policy

An exact native relation alone does not determine the timing or information available to a decision maker. This matters if the stated purpose leaves that policy unspecified.

For a minimal diagnostic, let the native law be

\[
0\le d\le1,\quad 0\le t\le1,\quad t=d.
\]

The phrase “accommodate every demand” permits two policies unless the task specifies otherwise:

* Retune \(t\) after the demand \(d\) is known: \(\forall d\in[0,1]\;\exists t\;t=d\), which is true.
* Use one fixed \(t\) for all demands: \(\exists t\;\forall d\in[0,1]\;t=d\), which is false because \(d=0\) and \(d=1\) demand different \(t\).

The same native relation is the diagonal segment in the \((d,t)\)-plane. Under the first policy, each vertical demand line intersects it and the policy is the diagonal selection \(t=d\). Under the second policy, a single horizontal setting must intersect the diagonal at every demand, which no setting does. The clarification “may the setting depend on demand after demand is known?” supplies the missing information and licenses the corresponding reading. Both conclusions and their graphical tests are determined once that policy is stated.

This is a control of purpose interpretation, not an independently selected discovery case. It does not show that a complete native question has an ambiguous answer. It shows why the designer must not silently supply a quantifier order when the words do not specify one.

## 9. Cost accounting and fair comparisons

Let a stage have \(n_k\) rows, of which \(l_k\) give lower bounds, \(u_k\) upper bounds and \(z_k\) are independent of the eliminated quantity. Before duplicate merging, the next stage has exactly

\[
z_k+l_ku_k
\tag{14}
\]

candidate rows. Recording these counts, their coefficient dimensions and the rational operand sizes makes the symbolic preprocessing visible. Iterating can grow the row count and coefficient lengths substantially; no polynomial bound or practical speed superiority follows from the termination theorem. Verifying the certificate is additional work. Parsing, native formalization, proof interpretation, layout and reader arithmetic are separate costs.

All real parameter values are handled by the quantified proof, not by a table of sampled successes. This is a material change from exhaustive finite transition tables: the source may have an uncountable extension, and the generated tests are symbolic expressions valid at every parameter value.

The comparison must allow the strongest ordinary methods:

| Route | Work that must be charged | What it can legitimately deliver |
|---|---|---|
| Ordinary native reasoning for one proposed input | Native formalization; a direct algebraic or linear-feasibility calculation; witness or contradiction | Exact answer and native witness/certificate for that point |
| Ordinary symbolic projection or parametric optimization | The same goal roles and elimination/projection work, with its own reductions and algorithms | The same universal feasible region and potentially the same useful inequalities |
| Generator supplied with the winning inspections | The supplied inspection formulas and native translation are an input cost; checking their necessity is not a sufficiency proof | The identical final diagram when the complete observation family and coverage warrant are supplied |
| Strongest existing diagram for the subject | All mathematical preprocessing required under the same public native access; native-to-mark dictionary and reading work | It may equal or improve the final display; no weaker baseline is imposed |
| The proposed procedure | All row compilation, cancellation pairs, exact arithmetic, certificate checking, human interpretations and graphic production | A finite sufficient family, native obstruction certificates, constructive feasible choices and a justified reading |

An expert may recognize a short physical or algebraic explanation before generic elimination produces it. Record that recognition and its proof; do not assign it zero discovery cost or call it an algorithmic output. A method already given the winning observation vocabulary can draw exactly the same figure with less discovery work. These are successful baselines, not failures of the proposed construction.

## 10. Trial record needed to establish discovery rather than retrospective explanation

Before an independent source is selected, freeze the native scope, inference rules, purpose-role extraction rule, elimination policy and resource declaration. A source author should supply native formulas and a native purpose, not the engine's prepared matrix, a cut vocabulary, a sufficient statistic or a drawing. The applying designer must record the literal clause compilation and the evidence for each varied/chosen role.

Retain the first selected source. Separate private author notes from the public brief. Preserve the procedure's generated comparisons and rejected rivals before revealing the intended explanation. Record compact descriptions, unit interpretations, elimination choices and graphical ideas the designer supplied beyond the generic algorithm. These are actual contributions even when their mathematics is established.

Give the next reader the native question, figure, legend, necessary exact dictionaries and stated arithmetic allowance before the producer's answer. Require an original native prediction, feasible witness or contradiction from the marks. Seal that reading before comparison with an independent native calculation. A changed law or purpose must be tested using its native meaning and its new quantifier roles, rather than merely relabelling the old answer.

A software-agent handoff establishes procedural information separation and an executed formal reading. It is not a human performance experiment. A family of subject adapters is a fair baseline, but a trial whose adapter already supplies the decisive weighted expression would not test the earlier native-to-inspection step claimed here.

## References and relation to established mathematics

Fourier–Motzkin elimination, nonnegative infeasibility certificates and exact polyhedral projection are established constructions. This proposal uses them as a complete rule for generating task-relative inspections from native affine laws and a quantified purpose. It does not claim historical novelty in those algorithms.

* J. N. Hooker, **Projection, Inference, and Consistency**, IJCAI 2016, pp. 4175–4178. Section 2 states the relation between projection and all consequences over the retained variables, then gives the lower/upper comparison rule for linear inequalities. Primary paper: <https://ijcai.org/proceedings/2016/625>.
* Pablo A. Parrilo and Sanjay Lall, **Linear Inequalities and Elimination**, CDC workshop, 2003. The authors' material develops positive-combination inference, exact elimination and native nonnegative certificates. Primary author-hosted notes: <https://www.mit.edu/~parrilo/cdc03_workshop/05_linear_elimination_2003_12_07_02_screen.pdf>.

The complete special-case proof above fixes the exact closed-real-affine semantics, all one-sided and degenerate cases, witness extraction, the meaning of the derived marks and the physical-reading qualification needed for this task. The independently supplied application establishes the separate procedural claim: the frozen construction led a designer from the withheld-answer native premises to the useful inspections and finished figure, and a fresh reader recovered the native conclusions. The completed handoff, reading and baseline evidence is recorded in [Q187-03-RESOLVED.md](Q187-03-RESOLVED.md), sections 5 and 8–10, and [OBLIGATION-LEDGER.md](OBLIGATION-LEDGER.md).
