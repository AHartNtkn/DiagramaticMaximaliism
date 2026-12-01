# Post-freeze holdout: overlapping circular coverage

## Provenance and result

The system was selected at **2026-12-01T15:18:29.732730+00:00**, after verifying the source manifest created at **2026-12-01T15:15:39.752063+00:00**. The selection was made by the blind holdout agent, not chosen by the parent agent. None of the declared control inputs uses this two-disc arrangement.

| Item | Value |
|---|---|
| Raw input | `worlds/holdout_overlapping_discs.json` |
| Raw input SHA-256, exact file bytes | `c1e4a5285c473489a3fb71dc0e4bf646c8ea0fd758100bdd4b92aca246ba2339` |
| Freeze manifest SHA-256 | `15de14f7eb9934d85f754efe6a06dca9fa3f6f95e3c425d297d77ccf7cc12ae5` |
| Frozen source aggregate SHA-256 | `4f945062b94aa6a73cc6899c1fa954e527d4dffb1097c07cb1e4813a4cb292c3` |
| Source manifest entries | 30 |
| Selection and measured results | `holdout-record.json` |
| Complete certificate | `certificates/holdout_overlapping_discs.json` |
| Exact and pointer replay report | `reports/holdout-node-replay.json` |
| One-system offline demonstrator | `reports/holdout.html` |

The unchanged synthesizer, isolated checker, runtime replay, and HTML generator accepted this input. No executable source, schema, vocabulary, checker interface, or declared control was changed. The complete raw encoding is delivered in the JSON above; it is not a proposal or a domain-specific extension to the compiler.

The checker establishes the algebraic and finite-path claims listed below. The independent proofs in this document additionally establish the intended squared-distance interpretation, the complete global chamber classification for this system, and one global path obstruction. Those global proofs are **not** claimed as generic checker outputs.

## 1. Mathematical system and raw predicates

The parameter is a target point \(p=(x,y)\) in the closed square \(D=[-4,4]^2\). Two closed sensor discs have centers

\[
c_L=(-3/4,0),\qquad c_R=(3/4,0)
\]

and radius \(5/4\). The input gives their squared-distance predicates directly:

\[
\begin{aligned}
f_L(x,y)&=(x+3/4)^2+y^2-25/16
         =x^2+y^2+3x/2-1,\\
f_R(x,y)&=(x-3/4)^2+y^2-25/16
         =x^2+y^2-3x/2-1.
\end{aligned}
\]

Consequently \(f_i<0\) means strict interior membership in disc \(i\), \(f_i=0\) means membership in its boundary circle, and \(f_i>0\) means exclusion from its closed disc. These equivalences follow by subtracting the squared radius from the squared Euclidean distance. Both raw wall scales are 1; the hysteresis threshold is \(\eta=1/8\).

The exact fact predicates specify closed-disc coverage, separate circle-contact flags, zero coverage, left-only coverage, right-only coverage, double coverage, and simultaneous circle intersection. On wall-free parameters, the four coverage labels are exactly the four sign pairs. At a wall, contact flags and closed-disc coverage remain defined. Thus a boundary sample is not silently assigned an open chamber.

The scene displays the sensor centers, the target, the two circle-intersection points, and range segments guarded by actual coverage. Each sensor disc drawing is a polygon through 32 exact rational points on its circle. Its straight edges approximate the circular boundary. The scene drawing does not define the predicates; the exact polynomials above do.

## 2. Independent global chamber and wall proof

### Intersections and transversality

Since \(f_L-f_R=3x\), any simultaneous zero has \(x=0\). Substitution gives \(y^2-1=0\). Therefore the circles meet at exactly

\[
(0,1),\quad(0,-1).
\]

At either point the determinant of the two gradient rows is

\[
\det\begin{pmatrix}3/2&2y\\-3/2&2y\end{pmatrix}=6y\ne0.
\]

Both intersections are transverse. Each individual circle is smooth because its gradient vanishes only at its center, where the wall polynomial is \(-25/16\), not zero.

### Four connected open chambers

The complement of the two walls in \(D^\circ=(-4,4)^2\) is partitioned by the four possible strict sign pairs:

| Signs \((f_L,f_R)\) | Region | A member |
|---|---|---|
| \((-,-)\) | Overlap of the open discs | \((0,0)\) |
| \((-,+)\) | Left crescent | \((-3/4,0)\) |
| \((+,-)\) | Right crescent | \((3/4,0)\) |
| \((+,+)\) | Exterior of the closed discs | \((0,2)\) |

Every region is path connected, as follows.

The overlap is an intersection of convex open discs and is nonempty, hence is convex and path connected.

For the left crescent, let \(h(y)=\sqrt{25/16-y^2}\) for \(|y|<5/4\). Its horizontal section is exactly

\[
-3/4-h(y)<x<\min\{-3/4+h(y),\;3/4-h(y)\}.
\]

Both endpoint functions are continuous. The width is \(\min\{2h(y),3/2\}>0\). The map sending \((y,t)\in(-5/4,5/4)\times(0,1)\) to the point obtained by interpolation between those endpoints is a homeomorphism onto the crescent. In particular it is path connected. Reflection across \(x=0\) proves the same for the right crescent. Both crescents lie strictly inside the parameter square.

For the exterior, each closed disc contains the origin and is convex. Its intersection with any ray from the origin is an initial interval: once a point on that ray is outside the disc, every farther point is outside it. Also both discs lie in the Euclidean ball of radius 2, by the triangle inequality \(3/4+5/4=2\). Any exterior point can therefore move radially to the square perimeter \(\max(|x|,|y|)=3\) while staying exterior. An outward segment is safe by the initial-interval property; an inward segment from farther away has Euclidean norm at least 3 and is safe as well. These segments stay in \(D^\circ\). The square perimeter is connected and exterior, proving exterior path connectivity.

Each strict sign region is nonempty and connected. A continuous path cannot change a strict sign without attaining zero. Therefore these four regions are **exactly the four connected open chambers**. This proves completeness and connectivity; neither conclusion is inferred from the finite sample list.

### Wall arcs and the square boundary

On the left circle, \(f_R=-3x\). Its arc with \(x>0\) is strictly inside the right disc, and its arc with \(x<0\) is strictly outside the right disc. On the right circle, \(f_L=3x\), giving the reflected classification. Removing the two intersection points splits each circle into two connected open arcs. The circular arrangement therefore has **four one-dimensional open wall arcs and two zero-dimensional crossing strata**.

The circular walls lie strictly inside \(D\). The four-chamber statement concerns \(D^\circ\). For a smooth stratification of the entire closed square, also take its four open boundary edges and its four vertices as strata; they all have sign \((+,+)\). The generic certificate does not enumerate these global strata.

## 3. Certified local patches

For both walls the checker confirms derivative bounds \((19/2,8)\) and the \(\ell_\infty\)-Lipschitz bound \(L=35/2\) on \(D\). Indeed \(|2x\pm3/2|\le19/2\) and \(|2y|\le8\).

For an off-wall sample, the emitted radius is half the minimum of its coordinate-boundary distances and \(|f_i|/L\). Thus the entire positive-radius patch stays in the domain and preserves both strict signs. The six certified positive-radius patches are:

| Sample | Parameter | Signs | Radius |
|---|---|---|---:|
| `outside_above` | \((0,2)\) | \((+,+)\) | \(3/35\) |
| `outside_below` | \((0,-2)\) | \((+,+)\) | \(3/35\) |
| `left_crescent` | \((-3/4,0)\) | \((-,+)\) | \(11/560\) |
| `right_crescent` | \((3/4,0)\) | \((+,-)\) | \(11/560\) |
| `overlap` | \((0,0)\) | \((-,-)\) | \(1/35\) |
| `upper_overlap` | \((0,3/4)\) | \((-,-)\) | \(1/80\) |

The other eight samples lie on one or both circles and have radius zero. These are **six local patches, not six chambers**, and are not a finite cover of all four chambers.

## 4. Full-segment positive and negative checks

All path conclusions quantify over their complete closed affine segments. There are 14 authored paths, 21 edges, 10 legal paths, and 4 illegal paths under their respective declared invariants.

| Path | Checked result | Mathematical purpose |
|---|---|---|
| `exterior_direct_illegal` | Illegal | The horizontal route from \((-3,0)\) to \((3,0)\) enters both discs. |
| `exterior_rectangular_detour` | Legal | Three segments through \((-3,3),(3,3)\) preserve strict exterior clearance. |
| `coverage_axis_scan` | Legal | Four wall events, including both endpoint contacts; the declared bound \(4-x^2\ge0\) holds. |
| `tangent_inclusive` | Legal | The line \(y=5/4\) avoids both open disc interiors. |
| `tangent_strict_illegal` | Illegal | The same line touches both closed discs. |
| `irrational_chords` | Legal | Four distinct irrational circle-crossing parameters at fixed \(y=1/2\). |
| `upper_corner_left_then_right` | Legal | Local route crossing left then right. |
| `upper_corner_right_then_left` | Legal | Local route crossing right then left. |
| `upper_corner_loop` | Legal | Four-edge closed loop with word left, right, left, right. |
| `stationary_overlap` | Legal | Constant off-wall path with empty action word. |
| `upper_corner_simultaneous` | Legal | A legal parameter path with ambiguous simultaneous action order. |
| `exclusive_transfer_illegal` | Illegal | Strict exclusive coverage is violated between sensor centers. |
| `strict_endpoint_failure` | Illegal | Strict clearance fails exactly at the initial endpoint. |
| `constant_left_wall_stratum` | Legal | A constant point on the left circle has an identically zero wall restriction. |

Path legality is relative to its invariants. In particular, the scan paths intentionally cross coverage boundaries; they do not claim strict obstacle avoidance.

The rectangular exterior detour has minimum wall value \(7/2>0\): on each vertical edge the nearest horizontal sensor-center distance is \(9/4\), and on the horizontal edge \(y=3\) the squared vertical distance alone is 9.

### Irrational crossings

For `irrational_chords`, \(x=-2+4t,y=1/2\), and the wall restrictions are

\[
f_L=16t^2-10t+1/4,\qquad f_R=16t^2-22t+25/4.
\]

Their roots, in chronological order, are

\[
\frac{5-\sqrt{21}}{16},\quad
\frac{11-\sqrt{21}}{16},\quad
\frac{5+\sqrt{21}}{16},\quad
\frac{11+\sqrt{21}}{16}.
\]

The certificate isolates them respectively in \((0,1/4),(1/4,1/2),(1/2,3/4),(3/4,1)\). These roots are irrational because 21 is not a rational square.

### Tangencies, endpoints, and identically zero restrictions

For both tangent paths, \(x=-2+4t,y=5/4\):

\[
f_L=(4t-5/4)^2,\qquad f_R=(4t-11/4)^2.
\]

Both restrictions have a double root, respectively \(5/16\) and \(11/16\). Their attained sign set is \(\{0,1\}\). Therefore both non-strict invariants hold, and both strict invariants fail. No crossing action is emitted.

The fixed joint-event partition uses the square-free least common multiple. Its roots consequently have multiplicity one, and its `root.event` field says `crossing` even for these tangency times. **Physical wall-crossing versus tangency must be read from the individual wall analyses and before/after sign vectors.** Those individual analyses correctly record multiplicity 2 and `tangency`. The broad rational isolators have `exact: null`; that field means no exact rational was found by the fixed isolation procedure, not that the root is irrational.

For `strict_endpoint_failure`, \(x=1/2+t/2,y=0\), so \(f_L=t(5+t)/4\). It is zero at \(t=0\) and positive afterward. The whole-closed-interval strict assertion correctly fails. For the stationary left-circle path, \(f_L\) is identically zero and is labeled `wall_following`, with no finite root list. No nonconstant affine segment can lie on a circle: its quadratic leading coefficient would be the positive squared length of its direction vector.

The 21 authored edges have **28 joint event records**: 20 ordered actions, 7 events without actions, and 1 simultaneous ambiguity. Individual wall analyses give 29 root records: 22 crossings, 3 endpoint contacts, and 4 tangencies. The simultaneous event contributes one joint root and two individual wall roots.

## 5. Finite search versus global path existence

The three finite catalogues contain 68 candidates and 133 edges in total. All candidates are checked, including those after the selected one. Their edges have 200 joint events: 180 ordered actions, 16 events without actions, and 4 simultaneous ambiguities.

| Search | Candidates | Legal candidates | Selection |
|---|---:|---:|---|
| `fine_grid_exterior_detour` | 48 | 6 | Index 14, waypoint \((-1,-3)\) |
| `coarse_grid_exterior_failure` | 10 | 0 | `no_legal_candidate` |
| `exclusive_transfer_obstruction` | 10 | 0 | `no_legal_candidate` |

### Independent clearance calculation

For segment \(a+td\), the squared distance to sensor center \(c\) is a quadratic in \(t\). If \(d\ne0\), its minimum on \([0,1]\) is attained at

\[
t_* = \min\left(1,\max\left(0,\frac{(c-a)\cdot d}{d\cdot d}\right)\right).
\]

Subtracting \(25/16\) gives the exact minimum wall value. This calculation derives from completing the square and is independent of the compiler's root analysis.

For exterior routes from \(A=(-3,0)\) to \(B=(3,0)\), the coarse grid is \(\{-2,0,2\}^2\). The direct candidate fails, and the nine one-waypoint candidates reduce by symmetry to:

| Waypoints | Minimum squared distance, over both sensors and edges | Minimum wall value |
|---|---:|---:|
| \((-2,0),(0,0),(2,0)\) | \(0\) | \(-25/16\) |
| \((0,\pm2)\) | \(81/52\) | \(-1/208\) |
| \((\pm2,\pm2)\) | \(81/116\) | \(-401/464\) |

Thus all ten candidates fail. The deficit \(1/208\) in the closest case is exact; it is not a floating-point tangency.

For the selected fine-grid waypoint \(Q=(-1,-3)\), the exact minima are:

| Edge | Sensor | Minimum squared distance | Minimum wall value |
|---|---|---:|---:|
| \(A\to Q\) | Left | \(729/208\) | \(101/52\) |
| \(A\to Q\) | Right | \(2025/208\) | \(425/52\) |
| \(Q\to B\) | Left | \(81/16\) | \(7/2\) |
| \(Q\to B\) | Right | \(729/400\) | \(13/50\) |

This proves strict exterior legality with minimum wall margin \(13/50\). It also proves that the coarse search's failure is not a global obstruction.

The fine grid is \(\{-3,-2,-1,0,1,2,3\}^2\). Removing the two endpoint waypoints and adding the direct path gives \(49-2+1=48\) candidates. Exactly six waypoints work: \((-1,\pm3),(0,\pm3),(1,\pm3)\). To prove exclusion of all others, let a waypoint be \((u,v)\) and \(m=|u|\). The edge joining it to the farther horizontal endpoint has minimum squared distance to that endpoint's nearby sensor

\[
\frac{81v^2}{16((3+m)^2+v^2)}.
\]

Strict clearance requires \(56v^2>25(3+m)^2\). If \(|v|\le2\), even the best case gives \(224<225\). If \(|v|=3\), the inequality requires \(m\le1\). Direct substitution in the segment minimum formula verifies those six remaining waypoints. In the specified lexicographic enumeration, six enumerated waypoint records with \(u=-3\) and seven with \(u=-2\) precede \((-1,-3)\); with the direct path at index 0, the first legal index is 14.

### A separate global nonexistence theorem

The exclusive-coverage search has endpoints \((-3/4,0)\), \((3/4,0)\) and invariant \(f_Lf_R<0\). Both endpoints have product \(-275/256\).

Any continuous path between these endpoints must have a parameter value with \(x=0\), by the intermediate value theorem. At every such point,

\[
f_Lf_R=(y^2-1)^2\ge0.
\]

Therefore **no continuous path**, with any number of segments or without an affine description, can preserve that invariant between these endpoints. This global theorem is proved here. The certificate itself proves only failure of its ten candidates.

## 6. Corner actions and loop diagnostic

The finite register is \(r=b_L+2b_R\), where \(b_i\in\{0,1\}\) is an occupancy bit. A transverse crossing toggles exactly its corresponding bit. The two permutations are

\[
L=[1,0,3,2],\qquad R=[2,3,0,1].
\]

Both are involutions. Direct application to all four register values gives

\[
LR=RL=[3,2,1,0],\qquad LRLR=[0,1,2,3].
\]

For the geometric bindings let

\[
A=(0,3/4),\;P=(1/4,1),\;B=(0,5/4),\;Q=(-1/4,1).
\]

All four vertices are off both walls. On \(A\to P\),

\[
f_L=(2t^2+12t-7)/16,\qquad f_R=(2t^2-7)/16.
\]

The first increases through one zero and the second stays negative. On \(P\to B\),

\[
f_L=(2t^2+7)/16,\qquad f_R=(2t^2+12t-5)/16.
\]

The first stays positive and the second increases through one zero. Thus \(A,P,B\) emits \(L,R\). Reflection proves that \(A,Q,B\) emits \(R,L\). Both stay in the strict local window \(1/2<y<3/2\), \(x^2<1/4\). The loop \(A,P,B,Q,A\) emits \(L,R,L,R\).

Three checked diagnostics result:

| Diagnostic | Path binding | Result |
|---|---|---|
| Upper-intersection commutation | Two legal paths from \(A\) to \(B\) | Equal actions on all four register values |
| Upper-corner loop versus stationary path | Both start and end at \(A\) | Identity action on all four register values |
| Single left flip versus identity | None | Different actions; purely algebraic diagnostic |

Both bound words are extracted from actual ordered path events and agree with their declared words. The two required inverse checks hold in each diagnostic. The unbound diagnostic is not labeled a geometric loop result.

On the direct path \(A\to B\), both wall restrictions equal \((2t-1)(2t+7)/16\). The simultaneous crossing at \(t=1/2\) matches both rules and is labeled `ambiguous_simultaneous`. No geometric action ordering is invented, even though these particular permutations commute.

The loop equality proves trivial occupancy action. It does not prove that the parameter loop contracts while excluding intersection points, does not establish nontrivial monodromy, and does not solve an unspecified group word problem.

## 7. Hysteresis and runtime behavior

All five traces use the frozen atomic sign-vector policy with \(\eta=1/8\). Each initial sample initializes the retained vector. Later zero-sign samples retain the previous vector. A nonzero actual vector replaces it only when every sign that differs from the retained vector has wall magnitude at least \(1/8\).

| Trace | Samples | Post-initial updates | Actual/retained disagreements |
|---|---:|---:|---:|
| `left_boundary_chatter` | 8 | 2 | 4 |
| `atomic_upper_corner` | 11 | 2 | 8 |
| `initial_double_stratum` | 5 | 2 | 2 |
| `full_loop_replay` | 5 | 4 | 0 |
| `tangent_trace` | 5 | 0 | 2 |
| **Total** | **34** | **10** | **16** |

The certificate and replay report give every actual sign vector, fact state, retained vector, retained fact state, and update flag.

For the single-wall chatter, the positive overshoot at \(x=17/32,y=0\) has \(f_L=81/1024<1/8\), so it is held. At \(x=9/16\), \(f_L=41/256>1/8\), so it updates. On return, \(f_L(15/32,0)=-79/1024\) is held, while \(f_L(7/16,0)=-39/256\) triggers the return update.

The two-wall trace explicitly tests an atomic decision. At \((1/16,17/16)\), the wall values are \((29/128,5/128)\). Both actual signs are positive and both differ from the retained negative signs; one magnitude is below \(1/8=16/128\), so the entire old vector remains. At \((0,17/16)\), both values are \(33/256>1/8\), so both signs update together. The reverse case \((-1/16,15/16)\) has values \((-27/128,-3/128)\) and is likewise held. This tests the stated atomic rule directly rather than inferring it from single-wall traces.

The initially zero trace preserves the explicit \((0,0)\) stratum label through an insufficient overshoot. Tangent trace samples never toggle the retained exterior vector. The full loop updates at all four later points and transports the exact event word \(L,R,L,R\).

The unchanged Node replay checked:

| Runtime check | Count |
|---|---:|
| Exact source trace samples | 34 |
| Samples through production pointer handlers | 34 |
| Certificate edges, including every search candidate | 154 |
| Live affine pointer segments | 29 |
| Certified motion playbacks | 5 |

All exact event partitions, individual wall root analyses, invariant analyses, hysteresis states, and bound playback words agreed with the independently checked certificate. The five playbacks are the selected detour, the two corner routes, the loop, and the stationary path. The full-loop pointer trace has no unresolved branch register.

Other pointer traces intentionally reach wall endpoints, initialize on a wall, or leave the bound corner's local invariant window. The runtime records unresolved branch diagnostics instead of silently supplying missing actions. These branch diagnostics are distinct from the actual coverage and retained hysteresis state, which remain defined. The replay report preserves the exact diagnostics.

Pointer quantization is the fixed 4096-step rational grid per parameter interval. The authored trace coordinates are representable on this grid. Replay executes the production handlers through a DOM/layout/event adapter; it is not a real-browser visual inspection. SVG contours and scene polygons remain approximate drawings. Hysteresis threshold units are polynomial squared-clearance units, not Euclidean signed-distance units.

## 8. Reproduction and scope

Run these commands from the `Q72` directory:

```sh
python3 freeze.py verify freeze-manifest.json
python3 synthesizer.py worlds/holdout_overlapping_discs.json certificates/holdout_overlapping_discs.json
python3 -I checker.py worlds/holdout_overlapping_discs.json certificates/holdout_overlapping_discs.json
node replay.js --spec worlds/holdout_overlapping_discs.json --certificate certificates/holdout_overlapping_discs.json --report reports/holdout-node-replay.json
python3 generate_html.py --specs worlds/holdout_overlapping_discs.json --certificates certificates/holdout_overlapping_discs.json --output reports/holdout.html
python3 freeze.py verify freeze-manifest.json
```

The one-system HTML generator reports one independently verified certificate and 391,075 output bytes. The default complete-suite runner discovers the new raw input without an executable change:

```sh
python3 run_all.py --clean-room
```

The final source-freeze check confirms that the same 30 source/interface/control entries still match the original manifest. The raw input hash and original selection timestamp remain unchanged in the selection record.

The demonstrated mathematical claims are specific and bounded: exact circle predicates, a proved four-chamber arrangement, six certified local patches, exhaustive closed-interval results for supplied/generated affine paths, deterministic finite search, atomic sampled hysteresis, and finite occupancy actions with two geometric path bindings. The global chamber proof and exclusive-transfer impossibility proof are supplied explicitly here. A general algorithm for global chamber enumeration, arbitrary continuous-path existence, or fundamental-group computation is not established by this holdout.
