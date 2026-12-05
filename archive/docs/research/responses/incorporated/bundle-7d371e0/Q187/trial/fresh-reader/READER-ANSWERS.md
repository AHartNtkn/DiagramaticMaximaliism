# Fresh-reader answers — Q187-03

## Results

| Public question | Answer |
|---|---|
| 1. Every real request in [2,6] × [1,3], at F=12 | **Yes.** The six affine residual minima are nonnegative, and a request-dependent native policy is given below. |
| 2. Simultaneous request (5,10/3), at F=12 | **No.** R6 has residual −1; every native choice would need at least 25/2 MW of fuel. |
| 2. H=5 with some nonnegative E | **Yes.** At E=0, use (B,T,C)=(5,0,0). |
| 2. E=10/3 with some nonnegative H | **Yes.** At H=2, use (B,T,C)=(0,7/3,1). |
| 3. Original promise after replacing F=12 by F=11 | **No.** The permitted request (6,3) violates R5 and R6. |
| 3. Largest upper electricity endpoint at F=11 | **5/2 MW, attained.** The rectangle [2,6] × [1,5/2] works. Every larger upper endpoint fails at its H=6 endpoint. |

These are the first submitted answers. No producer answers, independent answers, root resolution, native solver, or private source notes were consulted. `FIRST-READINGS.md` was recorded before exact arithmetic. Its initial answer directions and endpoint candidate are unchanged. The supplied images were inspected visually; no claim here rests only on a pixel gap or apparent coincidence.

## Sources and interpretation

Only the following authorized task material was used:

- Public brief: `/workspace/scratch/147d6c19b989/Q187-03/trial/source/BRIEF.md`.
- Reader dictionary: `/workspace/scratch/147d6c19b989/Q187-03/trial/designer/reader-legend.md`.
- Reader packet: `/workspace/scratch/147d6c19b989/Q187-03/trial/designer/reader-packet.pdf`, visually read through the five supplied `designer/rendered/reader-page-N.png` files.

Page citations below use **P1** for native laws and fixed questions, **P2** for the 12 MW map, **P3** for the 11 MW map, **P4** for mark decoding and reconstruction, and **P5** for necessity, sufficiency, and the rectangle proof. All exact arithmetic is reproducible with the accompanying `arithmetic.py`, using Python's `Fraction` and the printed formulas. `readings.json` records the rational results and all finite witness triples.

H and B are heat power in MW. E, T, and C are electric power in MW; the cogenerator's heat is 2C. F is available fuel power, and f=B+3T+4C is actual fuel power. Equipment-rate triples below are always ordered **(B,T,C)**. A request is selected before its equipment rates are selected; each request is a separate operating condition. [P1; public brief]

## Exact method used to read the maps

P4 and the standalone dictionary give the six residuals:

| Row | Residual required to be nonnegative | Native necessity relation from P5 |
|---|---|---|
| R1 | H | H=B+2C≥0 |
| R2 | E | E=T+C≥0 |
| R3 | 6−H+2E | H−2E=B−2T≤6 |
| R4 | 6+H−2E | 2E−H=2T−B≤6 |
| R5 | F−H−2E | H+2E=f−T≤F |
| R6 | 2F−H−6E | H+6E=2f−B≤2F |

For a request passing every row, I use the native reconstruction printed on P4:

\[
C=\min(H/2,E),\qquad B=H-2C,\qquad T=E-C.
\]

This produces the requested outputs by substitution. Equivalently,

\[
B=\max(H-2E,0),\qquad T=\max(E-H/2,0).
\]

R1–R4 give nonnegativity and B≤6, T≤3. Further,

\[
C\le\frac{H+2E}{4}\le\frac F4\le3
\]

for the two allowed fuel supplies F∈{11,12}. The first inequality compares a minimum with the arithmetic mean of H/2 and E. Its fuel is

\[
\begin{aligned}
f&=H+3E-C\\
 &=\max(H+2E,\ H/2+3E)\le F
\end{aligned}
\]

by R5 and R6. Thus passing these six tests supplies native rates, and violating a test supplies a native impossibility proof. This reconstruction claim is confined to the two stated fuel supplies. [P4 reconstruction; P5 sufficiency]

The dashed seam on P2 is H=2E. On its H≥2E side the policy is (H−2E,0,E); on its H≤2E side it is (0,E−H/2,H/2). These agree on the seam. The seam adds no native restriction. [P2 dashed mark; P4 dictionary]

For a rectangle [2,6] × [1,U] with U≥1, the six minima are obtained exactly as follows:

| Row | A point attaining its rectangle minimum | Minimum |
|---|---|---|
| R1 | (2,1) | 2 |
| R2 | (2,1) | 1 |
| R3 | (6,1) | 2 |
| R4 | (2,U) | 8−2U |
| R5 | (6,U) | F−6−2U |
| R6 | (6,U) | 2F−6−6U |

For example, R3 decreases as H increases and increases as E increases, so its minimum is 6−6+2·1=2. The signs of the other affine coefficients give the other endpoint choices. Every point of the real rectangle has each residual at least its listed minimum. This proves the whole-continuum claim; it is not an inference from a finite collection of feasible examples. [P4 rectangle reading act; P5 rectangle proof]

## 1. Original service promise

**Visual reading.** On P2, dotted P extends from H=2 to H=6 and E=1 to E=3. It appears entirely in the pale feasible region. Its upper-right vertex (6,3) coincides with the solid R5/R6 vertex and the dashed seam. I initially read the promise as feasible, with exact tests required for that coincidence.

**Whole-continuum proof.** At F=12 and U=3, the six minima above are

\[
(2,\ 1,\ 2,\ 2,\ 0,\ 0).
\]

Every residual is therefore nonnegative at every real request in the closed rectangle. The zeros cause no rejection because the solid boundary is included. At (6,3), specifically, R5=12−6−6=0 and R6=24−6−18=0. [P2 P, R5 and R6; P4 closed-boundary and rectangle rules]

**Native rates for every request.** Use C=min(H/2,E), B=H−2C, T=E−C separately at each request. Throughout this rectangle,

\[
0\le B\le4,\qquad 0\le T\le2,\qquad 0\le C\le3.
\]

The two balance equations hold by definition, and

\[
H+2E\le6+2(3)=12,\qquad
H/2+3E\le6/2+3(3)=12.
\]

Consequently f=max(H+2E,H/2+3E)≤12 for every permitted request. This is a complete native policy, with all equipment bounds and the fuel bound proved over the continuum. It establishes ∀(H,E) in the rectangle, ∃(B,T,C) meeting that request; a single fixed triple is not asserted to serve different requested outputs. [P1 timing; P4–P5 reconstruction]

The policy gives the following concrete corner witnesses:

| Request (H,E) | Native rates (B,T,C) | Actual fuel |
|---|---|---|
| (2,1) | (0,0,1) | 4 |
| (2,3) | (0,2,1) | 10 |
| (6,1) | (4,0,1) | 8 |
| (6,3) | (0,0,3) | 12 |

The corner witnesses illustrate the policy. The residual minima and universal native bounds are the proof for all intermediate real requests.

## 2. Simultaneous request and marginal deliveries

### Simultaneous request (5,10/3): impossible

**Visual reading.** The open Q mark on P2 is above the solid R6 side. The exact residual vector, ordered R1 through R6, is

\[
\left(5,\ \frac{10}{3},\ \frac{23}{3},\ \frac{13}{3},\ \frac13,\ -1\right).
\]

R6 is the violated row. From the native laws,

\[
H+6E=(B+2C)+6(T+C)=2(B+3T+4C)-B=2f-B.
\]

Since B≥0 and f≤12, every feasible request satisfies H+6E≤24. But the chosen request gives 5+6(10/3)=25. Equivalently, it would require f=(25+B)/2≥25/2>12. This contradicts every possible native triple, so no feasible witness exists. [P2 Q and R6; P5 R6 necessity certificate]

### H=5 with some nonnegative electricity: feasible

**Visual reading.** On P2, choose (H,E)=(5,0), on the admitted horizontal R2 side. Its residual vector is

\[
(5,\ 0,\ 1,\ 11,\ 7,\ 19).
\]

The native lift gives C=min(5/2,0)=0, B=5, T=0. Direct substitution gives

\[
H=5+2(0)=5,\qquad E=0+0=0,\qquad f=5+3(0)+4(0)=5\le12.
\]

All three rates lie in their required intervals. Thus the requested heat delivery is possible with E=0. [P2 axes and R2 side; P4 reconstruction]

### E=10/3 with some nonnegative heat: feasible

**Visual reading.** On P2, choose H=2 on the horizontal slice E=10/3. This point lies in the pale region. Its exact residual vector is

\[
\left(2,\ \frac{10}{3},\ \frac{32}{3},\ \frac43,\ \frac{10}{3},\ 2\right).
\]

The native lift gives C=min(1,10/3)=1, B=0, T=7/3. Its balances and fuel are

\[
H=0+2(1)=2,\qquad E=\frac73+1=\frac{10}{3},\qquad
f=0+3\left(\frac73\right)+4(1)=11\le12.
\]

Here 0≤B≤6, 0≤7/3≤3, and 0≤C=1≤3. Hence this electric delivery is possible with H=2. The two marginal witnesses have different output pairs; neither is a witness for the rejected simultaneous request. [P2 coordinate slice and fill; P4 reconstruction]

## 3. Reduced fuel supply

### Original promise fails

**Visual reading.** On P3 the dotted upper-right vertex (6,3) is above the solid feasible boundary. This permitted request is already enough to reject the original universal promise.

With F=11 its residual vector is

\[
(6,\ 3,\ 6,\ 6,\ -1,\ -2).
\]

The native R5 identity requires

\[
H+2E=f-T\le f\le11.
\]

At (6,3), H+2E=6+2(3)=12>11. Therefore no native equipment choice serves that request under the changed law. Only the available fuel bound has changed. [P3 dotted P and R5 side; P5 R5 certificate]

For completeness, the six residual minima over the unchanged rectangle are (2,1,2,2,−1,−2). The negative minima agree with the specific failed request; they do not deny that other requests in that rectangle remain feasible.

### Largest upper endpoint is 5/2 MW

**Visual reading.** On P3, the vertical line H=6 meets the solid R5 side at the E=2.5 grid level. This was the initial candidate endpoint, checked here exactly.

For a proposed upper endpoint U≥1, the variable residual minima are

\[
R4_{\min}=8-2U,\quad
R5_{\min}=5-2U,\quad
R6_{\min}=16-6U.
\]

Their respective restrictions are U≤4, U≤5/2, and U≤8/3. R5 is the limiting side. At U=5/2 the complete residual-minimum vector is

\[
(2,\ 1,\ 2,\ 3,\ 0,\ 1).
\]

Thus every real request in [2,6] × [1,5/2], including its entire boundary, is admitted. At its upper-right point, R5=0 while R6=1, so the exact limiting incidence is with R5. [P3 R5 and coordinate grid; P4 rectangle rule]

**Native policy for the whole new rectangle.** Again use C=min(H/2,E), B=H−2C, T=E−C. Here

\[
0\le B\le4,\qquad 0\le T\le\frac32,\qquad
0\le C\le\frac52.
\]

The balances hold by construction, and

\[
H+2E\le6+2\left(\frac52\right)=11,\qquad
H/2+3E\le3+3\left(\frac52\right)=\frac{21}{2}\le11.
\]

Therefore f=max(H+2E,H/2+3E)≤11 at every permitted request. Concrete witnesses are:

| Request (H,E) | Native rates (B,T,C) | Actual fuel |
|---|---|---|
| (2,1) | (0,0,1) | 4 |
| (2,5/2) | (0,3/2,1) | 17/2 |
| (6,1) | (4,0,1) | 8 |
| (6,5/2) | (1,0,5/2) | 11 |

**Every larger endpoint fails.** Let U>5/2 be any real proposed upper endpoint. Its rectangle permits (H,E)=(6,U). At this request,

\[
R5=11-6-2U=5-2U<0.
\]

Equivalently, write U=5/2+ε with ε>0; the residual is exactly −2ε. Every native choice would have to satisfy H+2E=f−T≤11, whereas this request has H+2E=6+2U>11. This rules out every larger endpoint, including arbitrarily small increases that the finite image could not distinguish. Together with the complete policy at U=5/2, it proves that **5/2 is an attained maximum**. [P3 limiting R5 side; P5 R5 necessity certificate]

## Inspection and arithmetic ledger

The counting units were fixed in `FIRST-READINGS.md`. Counts are procedural charges, not elapsed time or measurements of human reading speed. The map/dictionary decoding is charged explicitly; the exact calculation script also records its checks.

### Page inspections and transitions

The actual initial access/inspection sequence was:

`BRIEF → standalone legend → PDF1 → PDF2 → PDF3 → PDF4 → PDF5`.

This is **five visual PDF-page inspections**, **one standalone legend inspection**, and **six transitions** when moves from the brief and standalone dictionary are included. The PDF-only subsequence has **four page transitions**. It includes the move from the 12 MW map to the 11 MW map and the move from that map to the dictionary page. After this initial inspection, I calculated from the transcribed rules without reopening a page image. Later citations identify prior inspected material; they are not hidden zero-cost rereads.

| Conclusion or calculation | Inspected marks and pages | Finite point records | Point side tests | Rectangle endpoint-minimum calculations | Native lifts |
|---|---|---:|---:|---:|---:|
| Original promise and four corner examples | P2 dotted P, R1–R6, seam; P4 rule; P5 proof | 4 | 24 | 6 | 4 |
| Q rejection | P2 open Q and R6; P5 obstruction | 1 | 6 | 0 | 0 |
| Two marginal witnesses | P2 R2 side, axes, filled slice; P4 lift | 2 | 12 | 0 | 2 |
| Changed-law rejection | P3 original dotted P and R5; P5 obstruction | 1 | 6 | 6 | 0 |
| Maximum endpoint, rectangle, and corner examples | P3 R5 at H=6; P4 rule and lift; P5 proof | 4 | 24 | 6 | 4 |
| **Total** | | **12** | **72** | **18** | **10** |

Every recorded point is charged two coordinate lookups, for **24 coordinate charges**. This includes coordinates reused from rectangle endpoints and the same request coordinates on a different fuel-supply map; it does not assert 24 distinct glyph readings. The 72 point side tests are finite checks. The **18 endpoint-minimum calculations** cover three entire real rectangles; they are not counted as only 18 sample points.

The 10 native lifts use **10 divisions by 2, 10 minima, 10 multiplications by 2, and 20 subtractions**. Each reconstructed triple receives six finite native checks: two output balance equalities, three two-sided rate-interval checks, and one fuel inequality. This is **60 finite native checks**. The two admitted rectangles additionally have **12 universal native obligations**, six per rectangle, discharged by the symbolic bounds above. These universal proofs are distinguished from the finite checks.

There are **three native obstruction arguments**: Q under the original law; (6,3) under the reduced law; and (6,U) for every U>5/2. The final argument uses an exact sign for every positive ε, not a finite sample of larger endpoints. The printed R5/R6 identities and their native substitutions are part of these arguments, rather than free visual inference.

**Execution accounting.** The exact-arithmetic script was executed twice during preparation, before and after replacing a helper-based endpoint calculation with the same direct endpoint expressions. The conclusions did not change. The main table counts the final mathematical record set once. Charging both actual calculation passes gives **144 point side tests, 36 endpoint-minimum calculations, 20 native lifts, and 120 finite native checks**. Those reruns did not cause further visual page inspections or coordinate readings. These are counts in the declared mathematical units, not counts of Python bytecodes or auxiliary Fraction operations. The later metadata write and seal hashing do not evaluate additional residuals.

## Ambiguity, revisions, and procedural limits

No content needed for these answers was unreadable. No initial conclusion changed. Exact residuals resolved the page 2 boundary coincidence, the small Q-to-R6 separation, the reduced endpoint incidence, and every arbitrarily small endpoint increase. Unequal axis scales, unlabelled Euclidean lengths, decorative placement, the plotting frame, and region area were not used as native facts. The dashed seam was treated only as a change in witness formula. [P4 and standalone dictionary]

This is software-agent procedural separation. It establishes that this reader followed the public map/dictionary procedure and supplied complete native proofs and witnesses without consulting sealed answers. It does not establish human usability, comparative speed, or an independent human understanding result.

The accompanying `reader-seal.json` records hashes of the authorized inputs and these submitted outputs with UTC time. The seal is made before any external answer comparison.
