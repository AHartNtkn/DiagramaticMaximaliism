# Donor invocation: completed constructions and interpretation

## Result and provenance

Two initial candidates were constructed and submitted. Both were accepted without revision. The frozen selection service selected **candidate 2**, because its score is `(6 primitive pieces, 15 declared vertices, 5 reader AST nodes)`; candidate 1 scores `(7, 16, 5)`. My separate interpretive preference is **candidate 1**, whose planar coordinates retain all eight classes of native assignments modulo simultaneous bit complementation. This preference does not override the prescribed ranking.

The exact drawings are `submissions/candidate1_v0.svg` and `submissions/candidate2_v0.svg`; the corresponding immutable JSON scenes and receipts have the same stems. `candidate1.png` and `candidate2.png` are presentation images rasterized from those SVGs by the frozen rasterizer. I inspected both PNGs. `selection.json` records the actual mechanical choice.

This file records the meanings and proofs proposed during this runtime. The executable interpretation checks were performed **after construction and submission**; they are verification of these runtime outputs, not an adapter available before construction. `check_runtime.py` is complete and executable. Its actual results are in `interpretation_checks.json`.

I read the public native packet and brief, the admitted generic resources, and the permitted donor data. I did not read another invocation, a prepared control, a private checker, or a reference depiction. I did not retrieve external material or communicate with another agent during this invocation. No frozen resource or invocation file was modified.

## 1. What the donor identifies, and what it does not

The donor interprets every colored closed interval as bounds on the **same** real number. Its supplied feature record starts with 98 generated reader expressions and retains two after its recorded observations:

1. The intersection of all selected regions is nonempty.
2. Every selected region is nonempty, and each pair of selected regions has nonempty intersection.

These are two alternative source accounts; the donor record does not uniquely identify one. I did not rerun or claim authorship of the source feature search. Its 98 expressions and five adaptive observations are supplied evidence, not runtime construction effort.

For closed intervals the two accounts agree beyond the recorded finite pool. If every interval is nonempty and every pair intersects, choose an interval whose lower endpoint is greatest and one whose upper endpoint is least. Their intersection implies `max lower <= min upper`, so that entire closed interval is the simultaneous solution set. The converse follows by taking any point of a common intersection. An empty input interval invalidates the first condition. This proves the source equivalence directly.

The native target breaks the attempted transfer of pairwise testing: all six pairs are satisfiable, but all four equations are not. In both completed drawings the pairwise reader returns true for the full query while the native answer is false. `check_runtime.py` records this exact discrepancy. The pairwise account remains correct about the donor; it fails as a target bridge.

Literal reuse as closed intervals also fails. Any faithful interval construction would need all six pairs to intersect. The preceding endpoint proof would force all four intervals to intersect. No choice of interval endpoints repairs that conflict while retaining the same interval semantics and common-point reader.

The transferred relation is therefore **existence of one point belonging to every selected owned region**, with membership on boundaries admitted. The donor supplies evidence for that reader, not the target coordinate map, primitive kinds, native witnesses, or arrangement. Neither positive length nor positive area is the transferred criterion: a singleton intersection counts. The supplied closed-bound singleton observation supports this decision, and the completed target drawings require it.

Both candidates use exactly the same frozen-language reader:

```json
["ge", ["dimension", ["common", "selected"]], 0]
```

An empty intersection has dimension -1. A point, segment, or area region has dimension at least 0. Owner strings select visible ink; the reader never interprets their spelling or evaluates a native formula.

## 2. Native algebra used in both constructions

All additions in this section are in the field with two elements. Let the right-hand-side vector be `r = (0,0,0,1)`, and let

`d_i = x_i + x_(i+1) + r_i`,

with indices interpreted modulo four. Then `d_i = 0` means that equation `Ci` is satisfied. Summing the four expressions cancels every variable twice, giving

`d_0 + d_1 + d_2 + d_3 = 1`.

Consequently all four equations cannot hold: that would make every `d_i` zero.

Conversely, fix any omitted index `j` and prescribe `d = e_j`, the vector with its only nonzero coordinate at `j`. Put `y_i = r_i + d_i`. Its coordinate sum is zero. Set

`x_0 = 0`,
`x_1 = y_0`,
`x_2 = y_0 + y_1`,
`x_3 = y_0 + y_1 + y_2`.

The first three edge equations follow by cancellation, and the zero sum of `y` gives the fourth. This assignment violates exactly `Cj`. Thus **every proper subset of the four equations is satisfiable**, while the full set is not. The four single-defect witnesses, in coordinate order `(x0,x1,x2,x3)`, are:

| Sole violated equation | Native assignment |
|---|---|
| C0 | (0,1,1,1) |
| C1 | (0,0,1,1) |
| C2 | (0,0,0,1) |
| C3 | (0,0,0,0) |

Their bitwise complements give four further assignments with the same respective satisfaction patterns. The proof establishes all 15 native conjunction answers without assuming a target geometry.

## 3. Candidate 1: parity coordinates on two separated squares

### Native meanings and geometric construction

Define three parity coordinates

`a = x0 + x1`, `b = x1 + x2`, `c = x2 + x3`.

These determine a native assignment up to simultaneous bit complementation. A normalized inverse is

`(x0,x1,x2,x3) = (0, a, a+b, a+b+c)`.

The four equations become `a=0`, `b=0`, `c=0`, and `a+b+c=1`. Place a bit triple at planar coordinates

`(u,v) = (a + 2b, c)`.

Thus `b=0` uses the square `[0,1] x [0,1]` and `b=1` uses `[2,3] x [0,1]`. The gap makes the value of `b` recoverable from horizontal position. For the drawing, permit `a,c` to vary continuously from 0 to 1 within each square while keeping `b` discrete. The owned regions are:

| Owner | Exact region | Primitive pieces |
|---|---|---:|
| C0 | Vertical segments at u=0 and u=2, with 0<=v<=1 | 2 |
| C1 | Filled rectangle [0,1] x [0,1] | 1 |
| C2 | Bottom segments [0,1] x {0} and [2,3] x {0} | 2 |
| C3 | Segment (0,1)--(1,0), and segment (2,0)--(3,1) | 2 |

The two `C3` segments are the linear interpolations `a+c=1` for `b=0`, and `a=c` for `b=1`. At binary endpoints these are exactly `a+b+c=1` in the field. This choice of diagonal direction is the target-specific depictive decision.

The eight square corners have **exact** native membership semantics: a corner belongs to an owner's region if and only if its decoded native assignment satisfies that equation. `check_runtime.py` verifies this for all 16 assignments and all four owners, totaling 64 native/visible incidence checks.

### Soundness for continuous points, including witness extraction

A continuous point is not itself a binary native assignment. The following rounding argument shows that interpolation creates no false positive conjunction.

Given a point in the common intersection for a nonempty query, its square determines `b`; recover `a=u-2b` and `c=v`. Round `a` to `A=0` when `a<1/2`, and to `A=1` otherwise.

If `C3` is selected, set `C=1-A` in the left square, or `C=A` in the right square. The selected diagonal guarantees its parity equation. If `C0` is selected, then `a=0`, hence `A=0`. If `C2` is selected, then `c=0`; on the selected left diagonal this forces `a=1`, and on the right diagonal it forces `a=0`. In both cases the prescribed value of `C` is zero. If `C1` is selected, square membership forces `b=0`.

If `C3` is absent, round `c` independently by the same threshold. A coordinate already equal to zero remains zero. Again `C1` fixes `b=0` when selected.

Finally decode `(A,b,C)` by the normalized inverse. Every selected equation is satisfied. Conversely, any native witness maps to its bit corner, which belongs to all selected regions by exact corner membership. This proves both directions for every admitted query and for all continuous points, not merely sampled coordinates.

For the full query, `C0` intersected with `C1` is the left vertical segment. Intersecting with `C2` leaves `(0,0)`. This point does not belong to `C3`, so the common intersection is empty. Each triple has a different visible endpoint witness.

### Consequential arrangement

The service moved only `C0` by `(1,0)` while preserving ownership and labels. The full query then became visibly true at `(1,0)`, although its native answer stayed false. The receipt records that ablation. The diagonal orientation, square separation, and endpoint incidence are semantically consequential.

## 4. Candidate 2: planar incidence of four single-defect possibilities

### Construction and meaning

This candidate uses the single-defect proof from section 2 to compress feasibility witnesses. Set

`v0=(0,0)`, `v1=(4,0)`, `v2=(2,4)`, `v3=(2,1)`.

Associate vertex `vj` with the native assignment violating only `Cj`. These meanings are explained here; the scene has no assignment labels or witness decorations.

For `i=0,1,2`, draw the closed filled triangle with vertices `{v0,v1,v2,v3} minus {vi}` and assign it to `Ci`. Assign the three outer segments `v0--v1`, `v1--v2`, `v2--v0` to `C3`. There are four stable owned marks: three filled triangles and one union of three segments.

The position of `v3` strictly within the outer triangle makes the three filled triangles a subdivision of that triangle. Each of the first three regions omits exactly its corresponding outer vertex. The `C3` perimeter omits `v3`. Therefore `vj` belongs to exactly the three regions whose native equations its assignment satisfies.

This is a planar construction using tetrahedral face-incidence knowledge. It does not claim a homeomorphic planar image of the entire tetrahedral surface: the fourth face's interior is deliberately discarded, retaining its perimeter and all intersections needed for the conjunction queries.

### Proof of every query and extraction

The three filled triangles meet pairwise on the three segments from `v3` to the relevant outer vertex. All three meet exactly at `v3`. Since `v3` is not on the outer perimeter, all four regions have empty intersection.

For every proper query, choose an omitted index `j`. The point `vj` belongs to every selected region and supplies the corresponding single-defect native witness. This establishes completeness. For soundness, a nonempty selected intersection cannot select all four regions, by the geometric argument just given; its query is therefore proper and the native proof gives a witness.

A witness can also be extracted using the actual intersection: every nonempty intersection has one of `v0,v1,v2,v3` as a vertex. Choose such a geometric vertex and decode its associated assignment. For one selected filled region, choose one of its three vertices; for two selected regions, choose an endpoint of their intersecting segment; for a triple, use their unique intersection vertex. For `C3` alone, choose an outer vertex. The exact geometric intersections from the parsed SVG yielded 31 vertex checks in the post-construction script; every extracted assignment satisfied its query.

This diagram preserves existence of a satisfying assignment. It does not enumerate every satisfying assignment, preserve their multiplicities, or assign a binary interpretation to every point of a filled triangle. In particular the four native complement classes with three violated equations are unnecessary for conjunction feasibility and are omitted. This loss is explicit.

### Consequential arrangement and selection

Moving `C0` alone by `(1,0)` makes its triangle disjoint from the `C1` triangle. The service found the false visible reading for query `{C0,C1}` and preserved the moved scene and SVG. Ownership and labels remain identical. The original incidence, not merely the four labels, enables the native inference.

The fixed ranking selected this candidate for its six primitive pieces, ahead of the first candidate's seven. Its three filled triangles contribute nine declared vertices; the three outer segments contribute six, for a total of fifteen. The ranking measures these syntactic costs, not reader time or aesthetic quality.

## 5. Reader actions and comparison with the supplied description of a road control

For either drawing, the graphical reader selects the owned regions and decides whether their simultaneous intersection is empty. A sequential implementation uses `k-1` binary set intersections for `k` selected owners, followed by one emptiness decision. This is an operation description, not a measured human action count. For the full query it is three intersections and one emptiness decision. The frozen AST has five nodes under its own counting rule.

A human reading candidate 2 can intersect `C0` and `C1` along the segment from `v2` to `v3`, reduce to `v3` using `C2`, and observe that the purple perimeter `C3` excludes that point. Pairwise contact alone does not answer the question. If a witness is needed for a satisfiable query, the geometric endpoint or vertex can be decoded as described above; the Boolean reader itself performs no native assignment search.

The task describes a prepared road control that records native states and follows labeled arrows. I did not inspect it. The additional decision made here is how native simultaneous feasibility should become a relation among visible locations: parity-coherent diagonals in candidate 1, and closed region/vertex incidence in candidate 2. The reader uses no direction of travel, state-transition labels, or regrouped route steps. This does not imply that an arbitrary graph encoding cannot compute the same answers, and these runs do not establish a speed advantage over one.

## 6. Expertise, search accounting, and limits

Target-specific work consisted of canceling a binary cycle of equations; quotienting assignments by simultaneous complementation; designing a reversible parity coordinate map; selecting continuous interpolation with a rounding proof; identifying single-defect sufficient witnesses; arranging three triangles around an interior vertex; distinguishing filled regions from boundary strokes; and proving the final geometric/native equivalences.

The source correspondence alternatives were simultaneous membership and pairwise membership. I rejected literal collinear interval geometry for the proved reason above. Internal geometric reasoning also considered discrete point encodings of parity states, separated boundary sectors, concurrent half-plane restrictions with a broken line, nonconvex polygon alternatives, and triangle boundaries before settling on the two completed constructions. These were symbolic possibilities, not submitted scenes or an enumerated search. No tested parameter sweep or hidden geometric repair occurred.

Relevant prior mathematical knowledge includes elementary field algebra, convexity, simplex faces, planar triangle subdivisions, and rounding arguments. These are allowed prior knowledge; no historical novelty or absence of related model training is claimed. The new events in this run are the stated choice and construction from the supplied native packet and donor observations.

The recorded outcomes concern this finite native packet and the committed donor observation pool. Both source reader checks examined 1,465 observations. Both official scene checks examined 15 native subsets, 64 orders, and 64 parsed-SVG orders. Both found a geometry-sensitive ablation, and both verified unchanged frozen resources. There were two initial submissions, zero revisions, and zero rejected submitted scenes. Source-account and interval-transfer failures are reasoning outcomes, not additional verifier submissions. `effort.json` separates these quantities and records the post-construction interpretation checks.

## Reproduction

From any directory, run:

```bash
python3 /workspace/scratch/19391672f94f/q185r2/runs/donor/check_runtime.py
```

`construct.py` regenerates the two proposal JSON files. Immutable service archives, SVGs, receipts, and the mechanical selection already exist; submitting again with their existing version identifiers is intentionally prohibited by the service.
