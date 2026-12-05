# Q187-03: independent ordinary-native baseline

## Result

1. With 12 MW fuel, **every** request in \([2,6]\times[1,3]\) is feasible.
2. The simultaneous request \((H,E)=(5,10/3)\) is **infeasible**. Delivering \(H=5\) with some nonnegative \(E\), and delivering \(E=10/3\) with some nonnegative \(H\), are each feasible.
3. With 11 MW fuel, the original promise fails at \((6,3)\). With heat still in \([2,6]\) and electricity's lower endpoint still 1, the largest permissible upper electricity endpoint is **\(5/2\) MW**.

The exact native reduction, an explicit dispatch for every feasible real request in either fuel regime, exact diagrams, and reproducible rational checks are given below. `build_check.py --check-only` verifies the mathematical certificates without modifying this sealed output.

## Input isolation and provenance

The sole task-specific input read was `Q187-03/trial/source/BRIEF.md`, with SHA-256:

```
bad0d5764e11387a8b2461bb072fb728af96a3bd946b80fb9e71641a39fb4530
```

No other Q187-03 source, engine, guide, designer artifact, private note, competing output, or parent analysis was read before sealing. Generic installed Python libraries and font files were used for rendering. Every written artifact is in `Q187-03/trial/native-baseline/`.

This is a mathematical model, and the report makes no empirical claim about real equipment or reader performance. The method was selected to solve the public questions efficiently: an ordinary exact attainable-region diagram with explicit native witnesses. Its projected inequalities, dispatch formulas, endpoints, annotations, and geometry are all charged to this baseline's preparation.

## First insight and transformations

The first insight was to solve the two delivered-power identities for \(B,T\), leaving one dispatch variable:

\[
B=H-2C,\qquad T=E-C.
\]

Writing fuel consumption as \(L=B+3T+4C\), substitution gives

\[
L=H+3E-C.
\]

At a fixed request, increasing \(C\) reduces fuel consumption. Thus a minimum-fuel dispatch uses the largest admissible \(C\). This insight was obtained in the initial reasoning interval; the first timestamped record of the resulting derivation is 18:23:30 UTC, 112 seconds after the initial clock reading. A more precise time for the mental step was not recorded.

The transformations were:

1. Solve the two balance identities for \(B,T\).
2. Substitute into fuel consumption.
3. Translate every native capacity and the fuel limit into an upper or lower bound on \(C\).
4. Collect those bounds as one exact interval test.
5. Use maximum cogeneration to obtain a two-branch minimum-fuel dispatch.
6. Derive the delivered-power halfplanes by native coefficient identities.
7. Prove those halfplanes sufficient with that dispatch.
8. Draw the exact polygon, the promise rectangles, the two requested slices, and their witnesses or obstructions.

No Fourier–Motzkin elimination is used. The independent checker also avoids it: it enumerates native three-rate vertices and projects their exact convex hull.

## Direct native solver

For any real request and fuel limit, the native laws are equivalent to

\[
\max\!\left(0,\frac{H-6}{2},E-3,H+3E-F\right)
\;\le\;
\min\!\left(3,\frac H2,E\right).
\tag{1}
\]

The four lower bounds arise from \(C\ge0\), \(B\le6\), \(T\le3\), and \(L\le F\). The three upper bounds arise from \(C\le3\), \(B\ge0\), and \(T\ge0\). Therefore (1) is necessary and sufficient, including all endpoints. Whenever it holds, choose its right-hand side for \(C\), then put \(B=H-2C\), \(T=E-C\).

The function `direct_native_solver` implements exactly this test with `fractions.Fraction`. It does not use the polygon inequalities, precomputed vertices, or another solver. An infeasible result identifies a conflicting lower and upper bound. This direct solver works for arbitrary rational requests and fuel limits, beyond the two regimes used here.

## Exact attainable region for both fuel limits

For \(F\in\{11,12\}\), the attainable region is exactly

\[
\mathcal R_F=\left\{(H,E):
\begin{array}{rcl}
H&\ge&0,\\
E&\ge&0,\\
H-2E&\le&6,\\
2E-H&\le&6,\\
H+2E&\le&F,\\
H+6E&\le&2F.
\end{array}\right\}.
\tag{2}
\]

### Necessity and native coefficient identities

All four nontrivial halfplanes follow directly from the native equations:

\[
\begin{aligned}
H-2E &= B-2T\le B\le6,\\
2E-H &= 2T-B\le2T\le6,\\
H+2E &= B+2T+4C=L-T\le F,\\
H+6E &= B+6T+8C=2L-B\le2F.
\end{aligned}
\tag{3}
\]

Nonnegative native rates give \(H,E\ge0\). The checker verifies every coefficient in (3), together with \(L=H+3E-C\) and \(L-4C=B+3T\), using exact rational vectors in native order \((B,T,C)\).

### Sufficiency, dispatch, and the capacity simplification

For a point satisfying (2), set

\[
\boxed{
C=\min(H/2,E),\quad
B=\max(H-2E,0),\quad
T=\max(E-H/2,0).
}
\tag{4}
\]

The three rates are nonnegative and satisfy both balance identities. The two middle inequalities in (2) give \(B\le6\) and \(T\le3\). Their fuel consumption is

\[
L_{\min}=H+3E-\min(H/2,E)
=\max\!\left(H+2E,\frac{H+6E}{2}\right)\le F.
\tag{5}
\]

Finally \(4C\le B+3T+4C=L_{\min}\le F\le12\), so \(C\le3\). This proves every native constraint and establishes sufficiency for **every real point** in (2).

The bound \(C\le3\) needs no additional projected facet in these two regimes: nonnegative rates and \(L\le F\le12\) already imply it. The bound remains enforced by the direct native solver. The simplification does not assume anything about customer requests beyond (2).

On \(H\ge2E\), the dispatch is \((B,T,C)=(H-2E,0,E)\) and fuel is \(H+2E\). On \(H\le2E\), it is \((0,E-H/2,H/2)\) and fuel is \(H/2+3E\). Thus at least one of \(B,T\) is zero. Because \(C\) is as large as the two nonnegativity bounds allow, this dispatch minimizes fuel among all dispatches for the same request.

### Exact polygon geometry

The vertices, counterclockwise from the origin, are:

| Fuel \(F\) | Exact vertices \((H,E)\) |
|---|---|
| 12 | \((0,0),(6,0),(9,3/2),(6,3),(3/2,15/4),(0,3)\) |
| 11 | \((0,0),(6,0),(17/2,5/4),(11/2,11/4),(1,7/2),(0,3)\) |

The three varying vertices have formulas

\[
\left(\frac{F+6}{2},\frac{F-6}{4}\right),\quad
\left(\frac F2,\frac F4\right),\quad
\left(\frac{F-9}{2},\frac{F+3}{4}\right).
\]

Each is obtained by intersecting the two neighboring active equalities in (2). The remaining three vertices are \((0,0),(6,0),(0,3)\). Each of the six inequalities defines a boundary segment of positive length in both regimes, so none of the six can be removed without enlarging the region.

## Complete answers

### Question 1: the original promise at 12 MW

For \((H,E)\in[2,6]\times[1,3]\), the four nontrivial affine bounds are

\[
H-2E\le4<6,\quad 2E-H\le4<6,\quad
H+2E\le12,\quad H+6E\le24.
\]

The two nonnegativity bounds also hold. Equation (2) therefore includes the entire closed rectangle, and (4) gives equipment rates for every request. In particular, the extreme simultaneous request \((6,3)\) is served exactly at the fuel limit.

| Request \((H,E)\) | Rates \((B,T,C)\) | Fuel |
|---|---|---:|
| \((2,1)\) | \((0,0,1)\) | 4 |
| \((2,3)\) | \((0,2,1)\) | 10 |
| \((6,1)\) | \((4,0,1)\) | 8 |
| \((6,3)\) | \((0,0,3)\) | 12 |

The proof is the affine bound calculation and the explicit dispatch over the whole rectangle; it does not rely on these four example rows alone. Equivalently, convex interpolation of the four native dispatches would also serve every request in the rectangle, since all native laws are affine equalities or inequalities.

### Question 2: joint infeasibility and marginal feasibility

At \((5,10/3)\),

\[
H+6E=5+20=25>24.
\]

Identity (3) makes this impossible with 12 MW fuel. The direct interval test independently gives \(C\ge H+3E-12=3\) and \(C\le H/2=5/2\), an incompatible pair of bounds. Formula (5) gives the exact minimum fuel that would be required: \(25/2\) MW.

Both separate existence claims hold:

| Claim | Native rates \((B,T,C)\) | Delivered \((H,E)\) | Fuel |
|---|---|---|---:|
| Heat delivery 5 with some nonnegative electricity | \((5,0,0)\) | \((5,0)\) | 5 |
| Electricity delivery \(10/3\) with some nonnegative heat | \((0,4/3,2)\) | \((4,10/3)\) | 12 |

The diagrams show the complete slices, not just those witnesses. Substituting \(H=5\) into (2) gives

\[
E\in[0,19/6].
\]

Substituting \(E=10/3\) gives

\[
H\in[2/3,4].
\]

Every point on both closed segments is served by (4). The proposed pair lies beyond both segments.

### Question 3: changed fuel law and optimal endpoint

At \((6,3)\), formula (5) gives minimum fuel 12 MW. This allowed original request therefore fails when fuel is reduced to 11 MW. Either \(H+2E=12>11\) or \(H+6E=24>22\) proves failure directly.

For the repaired rectangle \([2,6]\times[1,5/2]\),

\[
H-2E\le4,\quad 2E-H\le3,\quad H+2E\le11,\quad H+6E\le21<22.
\]

Consequently every point is in \(\mathcal R_{11}\), and (4) serves every request. Its corners have these explicit dispatches:

| Request \((H,E)\) | Rates \((B,T,C)\) | Fuel |
|---|---|---:|
| \((2,1)\) | \((0,0,1)\) | 4 |
| \((2,5/2)\) | \((0,3/2,1)\) | \(17/2\) |
| \((6,1)\) | \((4,0,1)\) | 8 |
| \((6,5/2)\) | \((1,0,5/2)\) | 11 |

For any proposed larger upper endpoint \(U>5/2\), the permitted request \((6,U)\) violates \(H+2E\le11\). Writing \(U=5/2+d\), where \(d>0\), the violation is exactly \(2d>0\). This proves maximality over **all real larger endpoints**.

## Reusable conventional depiction

The five physical pages are:

1. `01_fuel12_promise.svg`: exact 12 MW attainable region and the entire original promise rectangle.
2. `02_joint_and_marginal.svg`: exact feasible slices for \(H=5\) and \(E=10/3\), the failed joint request, and marginal witnesses.
3. `03_fuel11_optimal_promise.svg`: exact 11 MW region, original promise, infeasible portion, largest repaired rectangle, critical dispatch, and universal obstruction to a larger endpoint.
4. `04_dictionary_and_region_proof.svg`: native dictionary, direct interval solver, exact coefficient identities, dispatch rule, sufficiency proof, and polygon coordinates.
5. `05_answers_and_continuum_certificates.svg`: all native answers and their continuum certificates.

`native_baseline_diagrams.pdf` is the same five pages. `contact_sheet.png` and `preview_01.png` through `preview_05.png` are raster previews of those pages and introduce no additional information. `geometry.json` records every rendered primitive and every declared semantic port.

The physical allowance is met by **3 A4 landscape main pages plus 2 dictionary/proof pages**. Every page is 297 × 210 mm. The minimum declared and PDF text size is 3.6 mm = 10.2047244 pt. Both SVG and PDF use DejaVu Sans. All plotted points use the same scale: 25 mm per heat MW and 39.6 mm per electric MW. The coordinates and endpoint labels are exact; the plot does not encode Euclidean distance as a plant quantity.

Semantic ports are the explicitly marked request coordinates. A mark used by multiple incident polygon or rectangle edges denotes the identical request, and is counted once. Distinct coordinates are distinct ports. The checker proves every pair of distinct ports has at least 4 mm ink separation by exact rational squared-distance comparisons, including marker radii and strokes. Minimum gaps are 30.8233 mm, **4.95 mm**, and 14.2955 mm on main pages 1–3 respectively. Proof pages have no semantic ports. The smallest gap is between \((5,19/6)\) and \((5,10/3)\) on page 2.

## Independent mathematical checks and continuum coverage

All native arithmetic uses `fractions.Fraction`. The checker performs three independent forms of verification:

1. **Direct native interval solver.** It substitutes the balance laws, forms the bounds on \(C\), and checks native rates for all requested witnesses and failure certificates.
2. **Native polytope projection.** For each fuel limit, it considers all \(\binom73=35\) triples of native boundary planes, solves each nonsingular three-variable system exactly, retains native-feasible intersections, projects all retained vertices by \((B,T,C)\mapsto(B+2C,T+C)\), and computes their exact planar convex hull. Each native polytope has eight vertices; the projected hull equals exactly the six listed region vertices. The native polytope is bounded by its capacity constraints, so its projection is the convex hull of the projected vertices.
3. **Piecewise-affine dispatch certificate.** It splits each six-halfplane region by \(H=2E\). Each branch has four exact vertices. On each branch, every native rate and every native constraint is affine in \(H,E\). Checking the native inequalities at all branch vertices therefore proves them over the entire convex branch. This agrees with the direct symbolic sufficiency proof.

The checker also verifies all six native coefficient identities, exact extrema of every region inequality on both promise rectangles, all slice endpoints, and the positive coefficient in the universal \(2d\) endpoint obstruction. No continuum claim depends on sampling.

## Cost ledger

These are explicit preparation and verification units, not estimates of a reader's mental effort. No reading-time experiment was performed. All diagram labels, aggregate constraints, coordinates, and answers were prepared by this baseline.

### Mathematical preparation charged here

| Prepared result | Unit and count |
|---|---|
| Solved balance equations | 2 variable-isolation identities |
| Substituted fuel expression | 1 affine identity |
| Direct feasibility interval | 7 bound expressions; 1 max-versus-min test |
| Maximum-cogeneration principle | 1 monotonicity argument |
| Canonical dispatch | 3 rate formulas; 2 affine branches |
| Minimum fuel | 1 maximum of 2 affine forms |
| Native coefficient certificates | 6 exact vector identities checked |
| Attainable-region constraints | 6 affine forms, instantiated at 2 fuel limits |
| Region geometry | 12 vertex placements across 2 regions; 9 distinct coordinates |
| Promise inclusion | 2 rectangles × 6 affine extrema = 12 extrema |
| Joint-versus-marginal slices | 2 exact interval derivations, 4 endpoint placements |
| Highlighted failed portion of the old promise | 1 four-vertex polygon, including the derived intersection \((4,3)\) |
| Listed corner/marginal witness tables | 10 native dispatch records |
| Universal strict endpoint obstruction | 1 symbolic identity with positive coefficient, \(2d>0\) |

### Exact checker workload from the completed build

One `*_constraint_evaluations` unit means one scalar affine inequality evaluated and compared; these counters force evaluation of every row. A linear-system unit is one attempted full system solve, not one arithmetic operation. These are validation costs in addition to the derivation and diagram preparation.

| Unit | Count |
|---|---:|
| Direct native solver calls | 30 |
| Canonical dispatch evaluations | 16 |
| Native scalar constraint evaluations | 602 |
| Planar scalar halfplane evaluations | 672 |
| 2×2 linear systems attempted | 114 |
| 2×2 systems solved / singular | 100 / 14 |
| 3×3 linear systems attempted | 70 |
| 3×3 systems solved / singular | 40 / 30 |
| Convex-hull orientation evaluations | 68 |
| Rectangle affine extrema | 12 |
| Symbolic coefficient identities checked | 6 |

### Rendered preparation

The exact page records total **172 text records, 87 line records, 13 polygon records, and 38 circle records**. Circle records include redraws of incident request marks. The main pages have 9, 11, and 13 distinct semantic ports, respectively, for 33 port placements across the three pages. The renderer also records exact page dimensions, minimum text size, and every port-spacing certificate in `check_results.json`.

### Production timestamps

All times are UTC on 2026-12-05.

| Recorded event | Timestamp |
|---|---|
| Initial source read / first production clock | 18:21:38 |
| First timestamped completed native derivation | 18:23:30 |
| First rendering attempt; color-name conversion issue identified | 18:28:48 |
| First complete mathematical check and five-page build passed | 18:28:53.857786 |
| Revised label position and exact rational port-gap audit passed | 18:30:00 |
| Final check/build run | Exact start/end in `check_results.json` |
| Seal and elapsed production seconds from 18:21:38 | Exact values in `SEAL.json` |

The first elapsed derivation record is 112 seconds. The first complete build passed after approximately 435.86 seconds. The final seal records the full production duration, including writing, figure correction, independent checking, and packaging. Automated build duration is separately recorded; it is not substituted for total production time.

## Reproduction and sealed outputs

From any working directory, verify the delivered seal without changing files:

```bash
python /workspace/scratch/147d6c19b989/Q187-03/trial/native-baseline/build_check.py --verify-seal
```

Run the exact mathematical checker without changing files:

```bash
python /workspace/scratch/147d6c19b989/Q187-03/trial/native-baseline/build_check.py --check-only
```

Rebuild all SVGs, page records, and mathematical certificates:

```bash
python /workspace/scratch/147d6c19b989/Q187-03/trial/native-baseline/build_check.py
```

The core checker and SVG generation require only Python's standard library. PDF generation additionally uses installed ReportLab and DejaVu Sans; previews additionally use PyMuPDF and Pillow. Rebuilding refreshes run timestamps in `check_results.json`, so it deliberately changes that file's hash. `--seal-only` can seal a deliberate rebuilt variant. `SHA256SUMS` hashes every deliverable except the two seal files; `SEAL.json` records the hash of `SHA256SUMS`, the source hash, the seal time, the elapsed production time, and the complete output-file list.

## Limits

The six-halfplane simplification and the drawn polygons are proved here for the two requested fuel limits. The native interval solver is more general, but the report makes no further changed-law claim. The physical spacing audit concerns distinct semantic request markers; mathematical curves meet where their represented constraints or request sets are incident. No empirical claim is made about how quickly an untrained reader can use these pages, and no competing output was inspected before this seal.
