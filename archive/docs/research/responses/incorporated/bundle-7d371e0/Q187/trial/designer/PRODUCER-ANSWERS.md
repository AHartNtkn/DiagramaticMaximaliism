# Producer answers, exact certificates, and resource account

**Producer-only material. Do not pass this file, producer JSON answers, geometry-data answers, the worklog, or the proposal to the fresh reader.** The authorized reader bundle is `reader-packet.pdf`, its five matching `reader-*.svg` pages, the public native source, and `reader-legend.md`.

## 1. Complete answers to the fixed native questions

### Question 1: the full original service promise is feasible

For every real H in [2,6] and E in [1,3], choose

\[
C=\min(H/2,E),\qquad B=H-2C,\qquad T=E-C.
\]

This is a complete request-dependent family of equipment rates, not merely four example settings. It gives the two balance equalities by substitution. Nonnegativity follows from C<=H/2 and C<=E. Its individual rates satisfy

\[
0\le B=\max(H-2E,0)\le4\le6,
\quad 0\le T=\max(E-H/2,0)\le2\le3,
\quad 0\le C\le3.
\]

Its fuel is

\[
B+3T+4C
=H+3E-\min(H/2,E)
=\max(H+2E,H/2+3E)\le\max(12,12)=12.
\]

Thus the construction covers every request in the rectangle, including its boundary. The source explicitly permits the rates to vary with the request.

The six visible residual minima over this rectangle, in R1 through R6 order, are **2, 1, 2, 2, 0, 0**. Each affine residual has a corner minimum; no finite sample is used to infer a continuum statement. Four illustrative native settings are:

| H | E | B | T | C | Fuel |
|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 0 | 0 | 1 | 4 |
| 2 | 3 | 0 | 2 | 1 | 10 |
| 6 | 1 | 4 | 0 | 1 | 8 |
| 6 | 3 | 0 | 0 | 3 | 12 |

### Question 2: joint infeasibility with separate attainability

The simultaneous request **H=5, E=10/3 is infeasible**. From the native laws, write f=B+3T+4C. Then

\[
H+6E=2f-B\le 2(12)-0=24.
\]

The requested left side is 5+6(10/3)=25. Hence it would imply 25<=24, or equivalently 0<=-1. This is R6, engine inspection I14. Its canonical engine multiplier vector over N0 through N10 is

`(2,1,6,0,1,0,0,0,0,0,2)`.

Adding its native rows cancels B, T and C. The simpler equivalent positive certificate is N0+6N2+N4+2N10, since N0+N1 is the zero equality. Both exact equations are checked. Every other original engine final inspection passes at this query; the I13 equality H+3E=15 and the positive R5 residual 1/3 therefore do not decide this case.

The separate claims are feasible:

| Requested claim | Complete delivered request (H,E) | B | T | C | Fuel |
|---|---|---:|---:|---:|---:|
| Deliver H=5 with some nonnegative E | (5,0) | 5 | 0 | 0 | 5 |
| Deliver E=10/3 with some nonnegative H | (2/3,10/3) | 0 | 3 | 1/3 | 31/3 |

Each triple satisfies both native balances, all six rate bounds, and the original fuel inequality. The second claim delivers its cogenerated heat; it does not discard it.

The first rival, separate attainability implying joint attainability, is therefore rejected by this fixed native comparison. In fact, even the exact marginal ranges would fail as a joint test: original H ranges from 0 through 9 and E from 0 through 15/4, but the Cartesian product of these ranges admits the rejected tuple. The upper bounds follow from (R3+R5)/2 and (R4+R6)/8. Native witnesses at their endpoints are (B,T,C)=(6,0,3/2) and (0,3,3/4), respectively. Scaling these witnesses from zero fills each separate interval. These ranges are a strengthened producer comparison, not the source of the first rival.

### Question 3: original promise fails; the largest new electricity endpoint is 5/2

With F=11, the original request **(H,E)=(6,3)** fails. R5 gives

\[
H+2E=f-T\le11,
\]

while its requested left side is 12. Thus 0<=-1 is an exact native obstruction. R6 also fails, with residual 22-6-18=-2. Under the original law, the native setting (B,T,C)=(0,0,3) met this request using fuel 12; it supplies the changed-law comparison with unchanged native output meanings.

The largest upper electricity endpoint is

\[
\boxed{e_{\max}=5/2\text{ MW}}.
\]

For every H in [2,6] and E in [1,5/2], use the same general native lift. It satisfies B<=4, T<=3/2, C<=5/2, both balances, and

\[
f=\max(H+2E,H/2+3E)
\le\max(6+5,3+15/2)=11.
\]

The visible residual minima over the revised rectangle are **2, 1, 2, 3, 0, 1**. This proves every point of the rectangle is admitted. At the limiting right edge request (6,5/2), the rates are B=1, T=0, C=5/2 and fuel is exactly 11.

For any larger endpoint e=5/2+delta with delta>0, the allowed request (6,e) has R5 residual

\[
11-6-2e=-2\,\delta<0.
\]

This excludes every larger endpoint, without an integer-grid assumption or a pixel-comparison argument. Four illustrative settings in the revised rectangle are:

| H | E | B | T | C | Fuel |
|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 0 | 0 | 1 | 4 |
| 2 | 5/2 | 0 | 3/2 | 1 | 17/2 |
| 6 | 1 | 4 | 0 | 1 | 8 |
| 6 | 5/2 | 1 | 0 | 5/2 | 11 |

## 2. Native formalization and first construction

The preconstruction audit and its seal precede engine execution and substantive elimination. The source fixes the quantified timing: each individual (H,E) is known before B,T,C are chosen. All five quantities are real. No integer restriction, disposal mechanism, common setting across requests, or supplied aggregate inspection was inserted. Nine literal affine clauses become eleven normalized native inequalities. `changed-native.json` replaces only the right side of the fuel clause.

The first manual native substitution after sealing was B=H-2C, T=E-C, fuel=H+3E-C. It gives the exact ordinary-native interval test

\[
\max\{0,(H-6)/2,E-3,H+3E-F\}
\le C\le
\min\{3,H/2,E\}.
\]

All four lower bounds must be no larger than all three upper bounds. This direct source-specific derivation is a complete alternative to the generic elimination route, and its twelve potential lower/upper comparisons should not be hidden when comparing methods. It was not supplied by the source author as an intended explanation. The generic engine independently eliminates B,T,C in their literal identifier order and retains every required pair before positive-proportional duplicate merging.

### Native normalized row dictionary

Every N row has the form left side <= bound. Equalities produce two opposite rows; all other normalization multipliers are positive. For this source all base normalization multipliers are 1.

| Row | Exact native inequality |
|---|---|
| N0 | H-B-2C <= 0 |
| N1 | -H+B+2C <= 0 |
| N2 | E-T-C <= 0 |
| N3 | -E+T+C <= 0 |
| N4 | -B <= 0 |
| N5 | B <= 6 |
| N6 | -T <= 0 |
| N7 | T <= 3 |
| N8 | -C <= 0 |
| N9 | C <= 3 |
| N10 | B+3T+4C <= F |

### Six displayed native certificates

| Displayed row | Exact positive native sum | Result |
|---|---|---|
| R1 | N1+N4+2N8 | -H <= 0 |
| R2 | N3+N6+N8 | -E <= 0 |
| R3 | N0+2N3+N5+2N6 | H-2E <= 6 |
| R4 | N1+2N2+N4+2N7 | -H+2E <= 6 |
| R5 | N0+2N2+N6+N10 | H+2E <= F |
| R6 | N0+6N2+N4+2N10 | H+6E <= 2F |

The source-specific dispatch interpretation is subsequently verified: maximize useful C under the output balances to get C=min(H/2,E), provided its equipment cap is respected. The six tests imply C<=(H+2E)/4<=F/4<=3 for the two requested supplies. This establishes sufficiency, not only necessity. It also shows why the native fuel demand is the maximum of two affine expressions and why H=2E is a useful witness seam. The native role audit, elimination rule and generated final expressions did not include this semantic naming in advance.

The formula for C is a separate proved convenience from the engine's specified reverse lifting, which chooses maximum lower bounds. `producer-query-answers.json` retains the engine's complete native witness and native-clause substitutions for each accepted query, alongside the convenience witness. Both satisfy the same native laws.

## 3. Changed law and graphical repair

The source changes only F from 12 to 11. The engine was rerun from the changed native JSON; its final family grows from sixteen to twenty rows because duplicate equalities among coefficient-and-bound vectors change. Keeping only the original engine row inventory would not be a faithful reconstruction of this run.

The separately proved six-row family remains equivalent for each stated supply. R1 through R4 stay fixed. R5 moves from H+2E=12 to H+2E=11; R6 moves from H+6E=24 to H+6E=22. The witness seam, axis meanings, physical scales, closed-boundary convention, and dotted original promise remain fixed. There is no changed native purpose or changed interpretation of the equipment rates. The moved boundaries remove the actual native request (6,3), so the repair preserves the changed native distinction.

The exact original polygon vertices, in boundary order, are

`(0,0), (6,0), (9,3/2), (6,3), (3/2,15/4), (0,3)`.

The exact changed polygon vertices are

`(0,0), (6,0), (17/2,5/4), (11/2,11/4), (1,7/2), (0,3)`.

`figure-geometry-data.json` records these exact rationals and checked native witnesses at every vertex. The PDF uses rational data converted to finite coordinates only for drawing. Exact printed formulas and certificates establish all-real membership. Neither polygon is clipped by the viewport.

## 4. Exact completeness, verification, and rebuild

`certificate.json` and `changed-certificate.json` are complete engine certificates, with literal native inputs, normalized base rows, distinct initial rows, every sign partition, every carry, all lower/upper pairs, every positive multiplier and normalization, duplicate result identities, retained canonical origins, every intermediate row's native weight vector, every final inspection, and structural counts. They are indispensable producer data and are not given to the fresh reader.

`simplification-certificates.json` proves every final engine row from the six displayed residuals, using a nonnegative weighted sum and a nonnegative constant slack. The full table is appended below. Thus omission is justified row by row, including true constants; no incompatible constant is discarded. Necessity of the six displayed tests follows from their native sums, and sufficiency follows from the native lift. The mathematical argument covers every real request under the stated two fuel supplies.

`verify_designer.py` calls the documented engine API to verify both full certificates and query twelve selected rational points. It checks twelve displayed native certificates, thirty-six exact simplification implications, ten selected canonical witnesses, twelve polygon-vertex canonical witnesses, all nine native clauses for each canonical witness, and twelve affine rectangle extrema. It preserves the two exact rejected-query obstructions. `designer-verification.json`, `producer-query-answers.json`, and `universal-rectangle-certificates.json` give the results. The continuous endpoint exclusion is the displayed symbolic -2delta argument, not a test-grid extrapolation.

Rebuild the mathematical checks with:

```bash
python3 /workspace/scratch/147d6c19b989/Q187-03/trial/designer/verify_designer.py
```

Rebuild all five PDF/SVG reader pages, geometry records, and rendered PNG pages with:

```bash
python3 /workspace/scratch/147d6c19b989/Q187-03/trial/designer/build_reader.py
```

The figure build requires ReportLab, PyMuPDF, and the two explicitly named DejaVu font files. It embeds fonts in the PDF and in each standalone SVG. It derives the polygon from the exact checked data and uses the same vector primitives for PDF and SVG. No manually completed template is required.

## 5. Access-sensitive comparisons and costs

| Approach | Information received | Work still required | What this application establishes |
|---|---|---|---|
| Ordinary direct native algebra | Public source and questions only | Two balance substitutions; derive the four-lower/three-upper C interval; reason about at most twelve pair comparisons or prove the maximum-cogeneration dispatch | It can solve this source directly and can be simpler than generic elimination. Its constructive strength is retained. |
| Generic engine under this trial | Designer-audited literal clauses, purpose roles, and fixed general rules | 34 or 38 lower/upper pairs, carries, positive normalization, duplicate checks, native certificate verification, and subsequent interpretation/simplification | A decisive family is generated without task-specific inspection coefficients in the input. Native formalization and interpretation remain charged. |
| Generator handed the winning vocabulary | The six displayed formulas and their task-specific meanings | Evaluate six residuals, check any supplied proofs, construct native witnesses, and render | It avoids discovering the useful formulas. That advantage is added information, not a competing discovery result. |
| Strong native operating-region depiction constructed here | Public source plus enough native derivation to justify its exact region | Obtain the same feasible polygon, native witness seam, and reconstruction/obstruction dictionary | The final subject-specific depiction can be as strong as the present figure. This trial does not claim historical novelty or superiority over every existing depiction. |

No external source-specific depiction, winning probe vocabulary, private source explanation, or source author's anticipated meaning was inspected. Consequently the final comparison is a mathematical access comparison, not a literature survey or an empirical timing contest. The parent may compare an independently prepared native baseline under the same public-input restriction. The present record makes no claim about its unseen result.

The production account distinguishes exact structural counts, actual drawing measurements, and prescribed reader operations. It does not conflate automated symbolic preprocessing with unaided visual recognition. Parsing the prose, preserving the quantifier order, deciding units, transcription, the first rival and marginal witnesses, direct substitution, six-row simplification, discovering and proving the dispatch meaning, selecting physical scales and line styles, writing the dictionary, and rendering are all charged design work.

For point reading the prescribed worst case is two axis lookups, six side tests, and exact residual arithmetic wherever finite ink is insufficient. One accepted-point native lift takes one division by 2, one minimum, one multiplication by 2, and two subtractions; checking all source clauses adds two balance tests, six equipment-bound tests and one fuel test. A rectangle needs at most 24 corner-row evaluations, or six endpoint-minimum calculations with the affine extremum argument. The two scenarios and dictionary require explicit page changes. These are operation counts, not measured human times.

The reader packet hides all selected question conclusions and selected native settings. It supplies the general witness and obstruction rules, the actual native regions, and the exact line dictionary. Recovering an answer requires a native coordinate/side comparison or the printed arithmetic; there is no answer panel to copy.

## 6. Sequential production failures and fixes

The first build stopped at a conservative proof-column bottom-margin assertion (remaining cursor 14.4 mm versus a 16 mm target). The proof wording and leading were shortened without going below 10 pt. The first completed visual review found that whitespace wrapping removed the intended separation between adjacent native equations and bounds; explicit semicolons now separate them. It also exposed the phrase "line intersection" where "permitted half-planes intersect" was mathematically required; that wording was corrected. These failures and fixes are recorded in order in `WORKLOG.md`. They were not replaced by a narrative of an immediately perfect drawing.

The main maps use 23 mm per heat MW and 35 mm per electric MW, measured at their native A4 size. The shorter final six-row figure does not erase the larger engine output, duplicate tests, simplification proofs, interpretation decisions, or dictionary cost.

## 7. Complete final engine certificates and omission proofs

The tables below use exact fractions. A native sum is an equality of complete coefficient-and-bound vectors, so B,T,C coefficients cancel. A displayed-residual sum plus slack is an exact identity with the engine residual. Every listed weight and slack is nonnegative. Full intermediate provenance is in the immutable generated certificate files and the pairing inventory appended after these tables.

### F=12: all 16 generated final inspections

| Engine row | Exact required relation | Positive normalized-native sum | Sum of displayed residuals | Constant slack |
|---|---|---|---|---|
| I0 | `-H <= 0` | `N1 + N4 + 2*N8` | `R1` | 0 |
| I1 | `-H + 2*E <= 6` | `N1 + 2*N2 + N4 + 2*N7` | `R4` | 0 |
| I2 | `-E <= 0` | `N3 + N6 + N8` | `R2` | 0 |
| I3 | `0 <= 0` | `N0 + N1` | `0` | 0 |
| I4 | `0 <= 1` | `1/6*N4 + 1/6*N5` | `0` | 1 |
| I5 | `E <= 4` | `N2 + 1/3*N4 + 1/3*N8 + 1/3*N10` | `1/8*R4 + 1/8*R6` | 1/4 |
| I6 | `E <= 6` | `N2 + N7 + N9` | `1/8*R4 + 1/8*R6` | 9/4 |
| I7 | `4*E <= 15` | `4*N2 + N4 + N7 + N10` | `1/2*R4 + 1/2*R6` | 0 |
| I8 | `H - 2*E <= 6` | `N0 + 2*N3 + N5 + 2*N6` | `R3` | 0 |
| I9 | `H <= 9` | `N0 + 1/2*N5 + 3/2*N6 + 1/2*N10` | `1/2*R3 + 1/2*R5` | 0 |
| I10 | `H <= 12` | `N0 + 3*N6 + 2*N8 + N10` | `1/2*R3 + 1/2*R5` | 3 |
| I11 | `H + 2*E <= 12` | `N0 + 3*N2 + N3 + N6 + N10` | `R5` | 0 |
| I12 | `H + 2*E <= 18` | `N0 + 2*N2 + 3*N6 + 2*N7 + N10` | `R5` | 6 |
| I13 | `H + 3*E <= 15` | `N0 + 3*N2 + N9 + N10` | `3/4*R5 + 1/4*R6` | 0 |
| I14 | `H + 6*E <= 24` | `2*N0 + N1 + 6*N2 + N4 + 2*N10` | `R6` | 0 |
| I15 | `H + 6*E <= 30` | `N0 + 6*N2 + 2*N4 + N5 + 2*N10` | `R6` | 6 |

### F=11: all 20 generated final inspections

| Engine row | Exact required relation | Positive normalized-native sum | Sum of displayed residuals | Constant slack |
|---|---|---|---|---|
| I0 | `-H <= 0` | `N1 + N4 + 2*N8` | `R1` | 0 |
| I1 | `-H + 2*E <= 6` | `N1 + 2*N2 + N4 + 2*N7` | `R4` | 0 |
| I2 | `-E <= 0` | `N3 + N6 + N8` | `R2` | 0 |
| I3 | `0 <= 0` | `N0 + N1` | `0` | 0 |
| I4 | `0 <= 1` | `1/6*N4 + 1/6*N5` | `0` | 1 |
| I5 | `E <= 6` | `N2 + N7 + N9` | `1/8*R4 + 1/8*R6` | 5/2 |
| I6 | `2*E <= 7` | `2*N2 + 1/2*N4 + 1/2*N7 + 1/2*N10` | `1/4*R4 + 1/4*R6` | 0 |
| I7 | `3*E <= 11` | `3*N2 + N4 + N8 + N10` | `3/8*R4 + 3/8*R6` | 1/2 |
| I8 | `4*E <= 23` | `4*N2 + N4 + 3*N6 + 4*N7 + N10` | `1/2*R4 + 1/2*R6` | 9 |
| I9 | `H - 2*E <= 6` | `N0 + 2*N3 + N5 + 2*N6` | `R3` | 0 |
| I10 | `H <= 11` | `N0 + 3*N6 + 2*N8 + N10` | `1/2*R3 + 1/2*R5` | 5/2 |
| I11 | `H <= 12` | `N0 + N5 + 2*N9` | `1/2*R3 + 1/2*R5` | 7/2 |
| I12 | `H + 2*E <= 11` | `N0 + 3*N2 + N3 + N6 + N10` | `R5` | 0 |
| I13 | `H + 2*E <= 17` | `N0 + 2*N2 + 3*N6 + 2*N7 + N10` | `R5` | 6 |
| I14 | `H + 3*E <= 14` | `N0 + 3*N2 + N9 + N10` | `3/4*R5 + 1/4*R6` | 1/4 |
| I15 | `H + 6*E <= 22` | `2*N0 + N1 + 6*N2 + N4 + 2*N10` | `R6` | 0 |
| I16 | `H + 6*E <= 28` | `N0 + 6*N2 + 2*N4 + N5 + 2*N10` | `R6` | 6 |
| I17 | `2*H <= 17` | `2*N0 + N5 + 3*N6 + N10` | `R3 + R5` | 0 |
| I18 | `2*H <= 23` | `2*N0 + N4 + 2*N5 + 3*N6 + N10` | `R3 + R5` | 6 |
| I19 | `4*H + 12*E <= 55` | `4*N0 + 12*N2 + N4 + 3*N6 + 5*N10` | `3*R5 + R6` | 0 |

## 8. Complete stage pairing inventory

Rows use coefficient order `(H,E,B,T,C)`. For a cancellation candidate the result is the stated positive normalization multiplied by the sum of its lower and upper weighted parents. For a carry it is the positive normalization times the parent. Repeated result IDs are precisely duplicate merges. No stage pair is omitted.

### F=12

Initial distinct rows:

| Row | Coefficients | Bound | Positive native weights |
|---|---|---|---|
| S0R0 | `(-1, 0, 1, 0, 2)` | 0 | `N1` |
| S0R1 | `(0, -1, 0, 1, 1)` | 0 | `N3` |
| S0R2 | `(0, 0, -1, 0, 0)` | 0 | `N4` |
| S0R3 | `(0, 0, 0, -1, 0)` | 0 | `N6` |
| S0R4 | `(0, 0, 0, 0, -1)` | 0 | `N8` |
| S0R5 | `(0, 0, 0, 0, 1)` | 3 | `N9` |
| S0R6 | `(0, 0, 0, 1, 0)` | 3 | `N7` |
| S0R7 | `(0, 0, 1, 0, 0)` | 6 | `N5` |
| S0R8 | `(0, 0, 1, 3, 4)` | 12 | `N10` |
| S0R9 | `(0, 1, 0, -1, -1)` | 0 | `N2` |
| S0R10 | `(1, 0, -1, 0, -2)` | 0 | `N0` |

#### Eliminate B: stage 1

Lower parents: `S0R2, S0R10`. Upper parents: `S0R0, S0R7, S0R8`. Carried parents: `S0R1, S0R3, S0R4, S0R5, S0R6, S0R9`.

| Candidate | Kind | Parent expression before normalization | Positive normalization | Retained result |
|---:|---|---|---|---|
| 0 | carry | `S0R1` | 1 | S1R1 |
| 1 | carry | `S0R3` | 1 | S1R2 |
| 2 | carry | `S0R4` | 1 | S1R3 |
| 3 | carry | `S0R5` | 1 | S1R6 |
| 4 | carry | `S0R6` | 1 | S1R7 |
| 5 | carry | `S0R9` | 1 | S1R9 |
| 6 | cancel | `1*S0R2 + 1*S0R0` | 1 | S1R0 |
| 7 | cancel | `1*S0R2 + 1*S0R7` | 1/6 | S1R5 |
| 8 | cancel | `1*S0R2 + 1*S0R8` | 1 | S1R8 |
| 9 | cancel | `1*S0R10 + 1*S0R0` | 1 | S1R4 |
| 10 | cancel | `1*S0R10 + 1*S0R7` | 1 | S1R10 |
| 11 | cancel | `1*S0R10 + 1*S0R8` | 1 | S1R11 |

Result rows:

| Row | Coefficients | Bound | Positive native weights | Retained candidate index |
|---|---|---|---|---:|
| S1R0 | `(-1, 0, 0, 0, 2)` | 0 | `N1 + N4` | 6 |
| S1R1 | `(0, -1, 0, 1, 1)` | 0 | `N3` | 0 |
| S1R2 | `(0, 0, 0, -1, 0)` | 0 | `N6` | 1 |
| S1R3 | `(0, 0, 0, 0, -1)` | 0 | `N8` | 2 |
| S1R4 | `(0, 0, 0, 0, 0)` | 0 | `N0 + N1` | 9 |
| S1R5 | `(0, 0, 0, 0, 0)` | 1 | `1/6*N4 + 1/6*N5` | 7 |
| S1R6 | `(0, 0, 0, 0, 1)` | 3 | `N9` | 3 |
| S1R7 | `(0, 0, 0, 1, 0)` | 3 | `N7` | 4 |
| S1R8 | `(0, 0, 0, 3, 4)` | 12 | `N4 + N10` | 8 |
| S1R9 | `(0, 1, 0, -1, -1)` | 0 | `N2` | 5 |
| S1R10 | `(1, 0, 0, 0, -2)` | 6 | `N0 + N5` | 10 |
| S1R11 | `(1, 0, 0, 3, 2)` | 12 | `N0 + N10` | 11 |

#### Eliminate T: stage 2

Lower parents: `S1R2, S1R9`. Upper parents: `S1R1, S1R7, S1R8, S1R11`. Carried parents: `S1R0, S1R3, S1R4, S1R5, S1R6, S1R10`.

| Candidate | Kind | Parent expression before normalization | Positive normalization | Retained result |
|---:|---|---|---|---|
| 0 | carry | `S1R0` | 1 | S2R0 |
| 1 | carry | `S1R3` | 1 | S2R2 |
| 2 | carry | `S1R4` | 1 | S2R3 |
| 3 | carry | `S1R5` | 1 | S2R4 |
| 4 | carry | `S1R6` | 1 | S2R5 |
| 5 | carry | `S1R10` | 1 | S2R8 |
| 6 | cancel | `1*S1R2 + 1*S1R1` | 1 | S2R1 |
| 7 | cancel | `1*S1R2 + 1*S1R7` | 1/3 | S2R4 |
| 8 | cancel | `1*S1R2 + 1/3*S1R8` | 3/4 | S2R5 |
| 9 | cancel | `1*S1R2 + 1/3*S1R11` | 3 | S2R9 |
| 10 | cancel | `1*S1R9 + 1*S1R1` | 1 | S2R3 |
| 11 | cancel | `1*S1R9 + 1*S1R7` | 1 | S2R6 |
| 12 | cancel | `1*S1R9 + 1/3*S1R8` | 3 | S2R7 |
| 13 | cancel | `1*S1R9 + 1/3*S1R11` | 3 | S2R10 |

Result rows:

| Row | Coefficients | Bound | Positive native weights | Retained candidate index |
|---|---|---|---|---:|
| S2R0 | `(-1, 0, 0, 0, 2)` | 0 | `N1 + N4` | 0 |
| S2R1 | `(0, -1, 0, 0, 1)` | 0 | `N3 + N6` | 6 |
| S2R2 | `(0, 0, 0, 0, -1)` | 0 | `N8` | 1 |
| S2R3 | `(0, 0, 0, 0, 0)` | 0 | `N0 + N1` | 2 |
| S2R4 | `(0, 0, 0, 0, 0)` | 1 | `1/6*N4 + 1/6*N5` | 3 |
| S2R5 | `(0, 0, 0, 0, 1)` | 3 | `N9` | 4 |
| S2R6 | `(0, 1, 0, 0, -1)` | 3 | `N2 + N7` | 11 |
| S2R7 | `(0, 3, 0, 0, 1)` | 12 | `3*N2 + N4 + N10` | 12 |
| S2R8 | `(1, 0, 0, 0, -2)` | 6 | `N0 + N5` | 5 |
| S2R9 | `(1, 0, 0, 0, 2)` | 12 | `N0 + 3*N6 + N10` | 9 |
| S2R10 | `(1, 3, 0, 0, -1)` | 12 | `N0 + 3*N2 + N10` | 13 |

#### Eliminate C: stage 3

Lower parents: `S2R2, S2R6, S2R8, S2R10`. Upper parents: `S2R0, S2R1, S2R5, S2R7, S2R9`. Carried parents: `S2R3, S2R4`.

| Candidate | Kind | Parent expression before normalization | Positive normalization | Retained result |
|---:|---|---|---|---|
| 0 | carry | `S2R3` | 1 | S3R3 |
| 1 | carry | `S2R4` | 1 | S3R4 |
| 2 | cancel | `1*S2R2 + 1/2*S2R0` | 2 | S3R0 |
| 3 | cancel | `1*S2R2 + 1*S2R1` | 1 | S3R2 |
| 4 | cancel | `1*S2R2 + 1*S2R5` | 1/3 | S3R4 |
| 5 | cancel | `1*S2R2 + 1*S2R7` | 1/3 | S3R5 |
| 6 | cancel | `1*S2R2 + 1/2*S2R9` | 2 | S3R10 |
| 7 | cancel | `1*S2R6 + 1/2*S2R0` | 2 | S3R1 |
| 8 | cancel | `1*S2R6 + 1*S2R1` | 1/3 | S3R4 |
| 9 | cancel | `1*S2R6 + 1*S2R5` | 1 | S3R6 |
| 10 | cancel | `1*S2R6 + 1*S2R7` | 1 | S3R7 |
| 11 | cancel | `1*S2R6 + 1/2*S2R9` | 2 | S3R12 |
| 12 | cancel | `1/2*S2R8 + 1/2*S2R0` | 1/3 | S3R4 |
| 13 | cancel | `1/2*S2R8 + 1*S2R1` | 2 | S3R8 |
| 14 | cancel | `1/2*S2R8 + 1*S2R5` | 2 | S3R10 |
| 15 | cancel | `1/2*S2R8 + 1*S2R7` | 2 | S3R15 |
| 16 | cancel | `1/2*S2R8 + 1/2*S2R9` | 1 | S3R9 |
| 17 | cancel | `1*S2R10 + 1/2*S2R0` | 2 | S3R14 |
| 18 | cancel | `1*S2R10 + 1*S2R1` | 1 | S3R11 |
| 19 | cancel | `1*S2R10 + 1*S2R5` | 1 | S3R13 |
| 20 | cancel | `1*S2R10 + 1*S2R7` | 1 | S3R14 |
| 21 | cancel | `1*S2R10 + 1/2*S2R9` | 2/3 | S3R11 |

Result rows:

| Row | Coefficients | Bound | Positive native weights | Retained candidate index |
|---|---|---|---|---:|
| S3R0 | `(-1, 0, 0, 0, 0)` | 0 | `N1 + N4 + 2*N8` | 2 |
| S3R1 | `(-1, 2, 0, 0, 0)` | 6 | `N1 + 2*N2 + N4 + 2*N7` | 7 |
| S3R2 | `(0, -1, 0, 0, 0)` | 0 | `N3 + N6 + N8` | 3 |
| S3R3 | `(0, 0, 0, 0, 0)` | 0 | `N0 + N1` | 0 |
| S3R4 | `(0, 0, 0, 0, 0)` | 1 | `1/6*N4 + 1/6*N5` | 1 |
| S3R5 | `(0, 1, 0, 0, 0)` | 4 | `N2 + 1/3*N4 + 1/3*N8 + 1/3*N10` | 5 |
| S3R6 | `(0, 1, 0, 0, 0)` | 6 | `N2 + N7 + N9` | 9 |
| S3R7 | `(0, 4, 0, 0, 0)` | 15 | `4*N2 + N4 + N7 + N10` | 10 |
| S3R8 | `(1, -2, 0, 0, 0)` | 6 | `N0 + 2*N3 + N5 + 2*N6` | 13 |
| S3R9 | `(1, 0, 0, 0, 0)` | 9 | `N0 + 1/2*N5 + 3/2*N6 + 1/2*N10` | 16 |
| S3R10 | `(1, 0, 0, 0, 0)` | 12 | `N0 + 3*N6 + 2*N8 + N10` | 6 |
| S3R11 | `(1, 2, 0, 0, 0)` | 12 | `N0 + 3*N2 + N3 + N6 + N10` | 18 |
| S3R12 | `(1, 2, 0, 0, 0)` | 18 | `N0 + 2*N2 + 3*N6 + 2*N7 + N10` | 11 |
| S3R13 | `(1, 3, 0, 0, 0)` | 15 | `N0 + 3*N2 + N9 + N10` | 19 |
| S3R14 | `(1, 6, 0, 0, 0)` | 24 | `2*N0 + N1 + 6*N2 + N4 + 2*N10` | 17 |
| S3R15 | `(1, 6, 0, 0, 0)` | 30 | `N0 + 6*N2 + 2*N4 + N5 + 2*N10` | 15 |
### F=11

Initial distinct rows:

| Row | Coefficients | Bound | Positive native weights |
|---|---|---|---|
| S0R0 | `(-1, 0, 1, 0, 2)` | 0 | `N1` |
| S0R1 | `(0, -1, 0, 1, 1)` | 0 | `N3` |
| S0R2 | `(0, 0, -1, 0, 0)` | 0 | `N4` |
| S0R3 | `(0, 0, 0, -1, 0)` | 0 | `N6` |
| S0R4 | `(0, 0, 0, 0, -1)` | 0 | `N8` |
| S0R5 | `(0, 0, 0, 0, 1)` | 3 | `N9` |
| S0R6 | `(0, 0, 0, 1, 0)` | 3 | `N7` |
| S0R7 | `(0, 0, 1, 0, 0)` | 6 | `N5` |
| S0R8 | `(0, 0, 1, 3, 4)` | 11 | `N10` |
| S0R9 | `(0, 1, 0, -1, -1)` | 0 | `N2` |
| S0R10 | `(1, 0, -1, 0, -2)` | 0 | `N0` |

#### Eliminate B: stage 1

Lower parents: `S0R2, S0R10`. Upper parents: `S0R0, S0R7, S0R8`. Carried parents: `S0R1, S0R3, S0R4, S0R5, S0R6, S0R9`.

| Candidate | Kind | Parent expression before normalization | Positive normalization | Retained result |
|---:|---|---|---|---|
| 0 | carry | `S0R1` | 1 | S1R1 |
| 1 | carry | `S0R3` | 1 | S1R2 |
| 2 | carry | `S0R4` | 1 | S1R3 |
| 3 | carry | `S0R5` | 1 | S1R6 |
| 4 | carry | `S0R6` | 1 | S1R7 |
| 5 | carry | `S0R9` | 1 | S1R9 |
| 6 | cancel | `1*S0R2 + 1*S0R0` | 1 | S1R0 |
| 7 | cancel | `1*S0R2 + 1*S0R7` | 1/6 | S1R5 |
| 8 | cancel | `1*S0R2 + 1*S0R8` | 1 | S1R8 |
| 9 | cancel | `1*S0R10 + 1*S0R0` | 1 | S1R4 |
| 10 | cancel | `1*S0R10 + 1*S0R7` | 1 | S1R10 |
| 11 | cancel | `1*S0R10 + 1*S0R8` | 1 | S1R11 |

Result rows:

| Row | Coefficients | Bound | Positive native weights | Retained candidate index |
|---|---|---|---|---:|
| S1R0 | `(-1, 0, 0, 0, 2)` | 0 | `N1 + N4` | 6 |
| S1R1 | `(0, -1, 0, 1, 1)` | 0 | `N3` | 0 |
| S1R2 | `(0, 0, 0, -1, 0)` | 0 | `N6` | 1 |
| S1R3 | `(0, 0, 0, 0, -1)` | 0 | `N8` | 2 |
| S1R4 | `(0, 0, 0, 0, 0)` | 0 | `N0 + N1` | 9 |
| S1R5 | `(0, 0, 0, 0, 0)` | 1 | `1/6*N4 + 1/6*N5` | 7 |
| S1R6 | `(0, 0, 0, 0, 1)` | 3 | `N9` | 3 |
| S1R7 | `(0, 0, 0, 1, 0)` | 3 | `N7` | 4 |
| S1R8 | `(0, 0, 0, 3, 4)` | 11 | `N4 + N10` | 8 |
| S1R9 | `(0, 1, 0, -1, -1)` | 0 | `N2` | 5 |
| S1R10 | `(1, 0, 0, 0, -2)` | 6 | `N0 + N5` | 10 |
| S1R11 | `(1, 0, 0, 3, 2)` | 11 | `N0 + N10` | 11 |

#### Eliminate T: stage 2

Lower parents: `S1R2, S1R9`. Upper parents: `S1R1, S1R7, S1R8, S1R11`. Carried parents: `S1R0, S1R3, S1R4, S1R5, S1R6, S1R10`.

| Candidate | Kind | Parent expression before normalization | Positive normalization | Retained result |
|---:|---|---|---|---|
| 0 | carry | `S1R0` | 1 | S2R0 |
| 1 | carry | `S1R3` | 1 | S2R2 |
| 2 | carry | `S1R4` | 1 | S2R3 |
| 3 | carry | `S1R5` | 1 | S2R4 |
| 4 | carry | `S1R6` | 1 | S2R5 |
| 5 | carry | `S1R10` | 1 | S2R9 |
| 6 | cancel | `1*S1R2 + 1*S1R1` | 1 | S2R1 |
| 7 | cancel | `1*S1R2 + 1*S1R7` | 1/3 | S2R4 |
| 8 | cancel | `1*S1R2 + 1/3*S1R8` | 3 | S2R6 |
| 9 | cancel | `1*S1R2 + 1/3*S1R11` | 3 | S2R10 |
| 10 | cancel | `1*S1R9 + 1*S1R1` | 1 | S2R3 |
| 11 | cancel | `1*S1R9 + 1*S1R7` | 1 | S2R7 |
| 12 | cancel | `1*S1R9 + 1/3*S1R8` | 3 | S2R8 |
| 13 | cancel | `1*S1R9 + 1/3*S1R11` | 3 | S2R11 |

Result rows:

| Row | Coefficients | Bound | Positive native weights | Retained candidate index |
|---|---|---|---|---:|
| S2R0 | `(-1, 0, 0, 0, 2)` | 0 | `N1 + N4` | 0 |
| S2R1 | `(0, -1, 0, 0, 1)` | 0 | `N3 + N6` | 6 |
| S2R2 | `(0, 0, 0, 0, -1)` | 0 | `N8` | 1 |
| S2R3 | `(0, 0, 0, 0, 0)` | 0 | `N0 + N1` | 2 |
| S2R4 | `(0, 0, 0, 0, 0)` | 1 | `1/6*N4 + 1/6*N5` | 3 |
| S2R5 | `(0, 0, 0, 0, 1)` | 3 | `N9` | 4 |
| S2R6 | `(0, 0, 0, 0, 4)` | 11 | `N4 + 3*N6 + N10` | 8 |
| S2R7 | `(0, 1, 0, 0, -1)` | 3 | `N2 + N7` | 11 |
| S2R8 | `(0, 3, 0, 0, 1)` | 11 | `3*N2 + N4 + N10` | 12 |
| S2R9 | `(1, 0, 0, 0, -2)` | 6 | `N0 + N5` | 5 |
| S2R10 | `(1, 0, 0, 0, 2)` | 11 | `N0 + 3*N6 + N10` | 9 |
| S2R11 | `(1, 3, 0, 0, -1)` | 11 | `N0 + 3*N2 + N10` | 13 |

#### Eliminate C: stage 3

Lower parents: `S2R2, S2R7, S2R9, S2R11`. Upper parents: `S2R0, S2R1, S2R5, S2R6, S2R8, S2R10`. Carried parents: `S2R3, S2R4`.

| Candidate | Kind | Parent expression before normalization | Positive normalization | Retained result |
|---:|---|---|---|---|
| 0 | carry | `S2R3` | 1 | S3R3 |
| 1 | carry | `S2R4` | 1 | S3R4 |
| 2 | cancel | `1*S2R2 + 1/2*S2R0` | 2 | S3R0 |
| 3 | cancel | `1*S2R2 + 1*S2R1` | 1 | S3R2 |
| 4 | cancel | `1*S2R2 + 1*S2R5` | 1/3 | S3R4 |
| 5 | cancel | `1*S2R2 + 1/4*S2R6` | 4/11 | S3R4 |
| 6 | cancel | `1*S2R2 + 1*S2R8` | 1 | S3R7 |
| 7 | cancel | `1*S2R2 + 1/2*S2R10` | 2 | S3R10 |
| 8 | cancel | `1*S2R7 + 1/2*S2R0` | 2 | S3R1 |
| 9 | cancel | `1*S2R7 + 1*S2R1` | 1/3 | S3R4 |
| 10 | cancel | `1*S2R7 + 1*S2R5` | 1 | S3R5 |
| 11 | cancel | `1*S2R7 + 1/4*S2R6` | 4 | S3R8 |
| 12 | cancel | `1*S2R7 + 1*S2R8` | 1/2 | S3R6 |
| 13 | cancel | `1*S2R7 + 1/2*S2R10` | 2 | S3R13 |
| 14 | cancel | `1/2*S2R9 + 1/2*S2R0` | 1/3 | S3R4 |
| 15 | cancel | `1/2*S2R9 + 1*S2R1` | 2 | S3R9 |
| 16 | cancel | `1/2*S2R9 + 1*S2R5` | 2 | S3R11 |
| 17 | cancel | `1/2*S2R9 + 1/4*S2R6` | 4 | S3R18 |
| 18 | cancel | `1/2*S2R9 + 1*S2R8` | 2 | S3R16 |
| 19 | cancel | `1/2*S2R9 + 1/2*S2R10` | 2 | S3R17 |
| 20 | cancel | `1*S2R11 + 1/2*S2R0` | 2 | S3R15 |
| 21 | cancel | `1*S2R11 + 1*S2R1` | 1 | S3R12 |
| 22 | cancel | `1*S2R11 + 1*S2R5` | 1 | S3R14 |
| 23 | cancel | `1*S2R11 + 1/4*S2R6` | 4 | S3R19 |
| 24 | cancel | `1*S2R11 + 1*S2R8` | 1 | S3R15 |
| 25 | cancel | `1*S2R11 + 1/2*S2R10` | 2/3 | S3R12 |

Result rows:

| Row | Coefficients | Bound | Positive native weights | Retained candidate index |
|---|---|---|---|---:|
| S3R0 | `(-1, 0, 0, 0, 0)` | 0 | `N1 + N4 + 2*N8` | 2 |
| S3R1 | `(-1, 2, 0, 0, 0)` | 6 | `N1 + 2*N2 + N4 + 2*N7` | 8 |
| S3R2 | `(0, -1, 0, 0, 0)` | 0 | `N3 + N6 + N8` | 3 |
| S3R3 | `(0, 0, 0, 0, 0)` | 0 | `N0 + N1` | 0 |
| S3R4 | `(0, 0, 0, 0, 0)` | 1 | `1/6*N4 + 1/6*N5` | 1 |
| S3R5 | `(0, 1, 0, 0, 0)` | 6 | `N2 + N7 + N9` | 10 |
| S3R6 | `(0, 2, 0, 0, 0)` | 7 | `2*N2 + 1/2*N4 + 1/2*N7 + 1/2*N10` | 12 |
| S3R7 | `(0, 3, 0, 0, 0)` | 11 | `3*N2 + N4 + N8 + N10` | 6 |
| S3R8 | `(0, 4, 0, 0, 0)` | 23 | `4*N2 + N4 + 3*N6 + 4*N7 + N10` | 11 |
| S3R9 | `(1, -2, 0, 0, 0)` | 6 | `N0 + 2*N3 + N5 + 2*N6` | 15 |
| S3R10 | `(1, 0, 0, 0, 0)` | 11 | `N0 + 3*N6 + 2*N8 + N10` | 7 |
| S3R11 | `(1, 0, 0, 0, 0)` | 12 | `N0 + N5 + 2*N9` | 16 |
| S3R12 | `(1, 2, 0, 0, 0)` | 11 | `N0 + 3*N2 + N3 + N6 + N10` | 21 |
| S3R13 | `(1, 2, 0, 0, 0)` | 17 | `N0 + 2*N2 + 3*N6 + 2*N7 + N10` | 13 |
| S3R14 | `(1, 3, 0, 0, 0)` | 14 | `N0 + 3*N2 + N9 + N10` | 22 |
| S3R15 | `(1, 6, 0, 0, 0)` | 22 | `2*N0 + N1 + 6*N2 + N4 + 2*N10` | 20 |
| S3R16 | `(1, 6, 0, 0, 0)` | 28 | `N0 + 6*N2 + 2*N4 + N5 + 2*N10` | 18 |
| S3R17 | `(2, 0, 0, 0, 0)` | 17 | `2*N0 + N5 + 3*N6 + N10` | 19 |
| S3R18 | `(2, 0, 0, 0, 0)` | 23 | `2*N0 + N4 + 2*N5 + 3*N6 + N10` | 17 |
| S3R19 | `(4, 12, 0, 0, 0)` | 55 | `4*N0 + 12*N2 + N4 + 3*N6 + 5*N10` | 23 |

## 9. Exact production measurements

| Structural measure | F=12 | F=11 |
|---|---:|---:|
| final_inspections | 16 | 20 |
| generated_candidates | 48 | 52 |
| generated_duplicate_rows | 9 | 8 |
| independent_row_carries | 14 | 14 |
| initial_distinct_rows | 11 | 11 |
| initial_duplicate_rows | 0 | 0 |
| largest_stage_rows | 16 | 20 |
| lower_upper_pairs | 34 | 38 |
| native_constraints | 9 | 9 |
| normalized_native_inequalities | 11 | 11 |
| variable_eliminations | 3 | 3 |

| Page | Category | Text lines | Drawn primitives | Request ports | Minimum type |
|---|---|---:|---:|---:|---:|
| reader-01-native-task | main | 46 | 1 | 0 | 10 pt |
| reader-02-fuel-12 | main | 37 | 58 | 11 | 10 pt |
| reader-03-fuel-11 | main | 36 | 57 | 10 | 10 pt |
| reader-04-dictionary | dictionary | 61 | 14 | 0 | 10 pt |
| reader-05-native-proof | proof | 55 | 8 | 0 | 10 pt |

The PDF is exactly five A4 landscape pages: three main pages and two dictionary/proof pages. Extracted PDF text has minimum size 10.0 pt. There are 235 separately placed text lines and 138 vector drawing primitives. The latter includes grid lines, ticks and page/table rules; it is not a count of distinct native laws.

All 99 nonincident pairs of request ports have a conservative painted-boundary separation of at least 12.779331 mm. The additional point-port-to-nonincident-admissibility-or-promise-boundary check covers 166 pairs and has minimum 4.554311 mm. Native-coordinate equality and exact segment incidence are separately listed, not miscounted as positive gaps. Square ports use a conservative circumscribed painted radius. Grid ticks and text labels are coordinate aids, not request ports.

The two map scales, every text bounding rectangle, every request-port coordinate and painted radius, every tested pair, and every intended incidence are in `reader-geometry.json`. These dimensions refer to the PDF at its native 297 mm by 210 mm size.
