# Find a continuous move that stays within two limits

Give a model of legal settings, two continuous readings and selectable settings. The compiler derives a diagram before you choose the endpoints or limits. For any selected pair it returns either a continuous route in the original coordinates, a separation of the legal settings, or an endpoint that already exceeds a limit.

## Try an arm with unequal links

An arm of lengths 3/4 and 5/4 reaches the tool position (1, 0) with the elbow above or below the axis. Can it reverse its elbow while keeping the tool close to (1, 0)? The first reading is twice the horizontal excursion and the second is three times the vertical excursion. The input supplies four direction coordinates, two unit-circle equations, the readings and three marked settings. It supplies no branch identities, motion routes or switch thresholds. [Source model](examples/short-first-link.json)

From the repository root, run with Python 3.12 and SymPy 1.14. Graphviz's `dot` is used only to lay out the optional SVG. Use a `.dot` output for a text description without Graphviz.

```sh
d=tools/engines/budgeted_motion
python tools/dm.py run budgeted_motion compile examples/short-first-link.json /tmp/motion-design.json
python "$d/render.py" /tmp/motion-design.json /tmp/motion.svg
python tools/dm.py run budgeted_motion query /tmp/motion-design.json above below '1/2' '9/2' /tmp/motion-cut.json
python tools/dm.py check budgeted_motion examples/short-first-link.json /tmp/motion-cut.json
python tools/dm.py run budgeted_motion query /tmp/motion-design.json above below '1/2' '3*sqrt(39)/4' /tmp/motion-path.json
python tools/dm.py check budgeted_motion examples/short-first-link.json /tmp/motion-path.json
```

![Two elbow branches meet only when the labelled switch condition holds. Each selected assembly attaches to its own branch.](examples/short-first-link.svg)

At horizontal limit $s=1/2$, the largest permitted tool coordinate is $x=5/4$. With vertical limit $t=9/2$, the farthest permitted point has squared radius $(5/4)^2+(3/2)^2=61/16<4$. The box also misses the inner circle of radius $1/2$. The two determinant signs separate the allowable configurations. At $t=3\sqrt{39}/4$, the corner $(5/4,\sqrt{39}/4)$ reaches the outer circle of radius 2 exactly. Follow the tool from $(1,0)$ to that corner and back on the other branch. Open `certificate.pieces` in the route output for the four original coordinates along each half of that move. A different solution appears at $(s,t)=(1,0)$, when the tool can reach $(1/2,0)$ and the arm can fold. The same design also handles the mark `further`, which requires $s\ge1/2$ before a move can begin.

To read the SVG, first check the two readings printed at each chosen endpoint. Trace any sequence of edges whose guards all hold for the *same* pair of limits. Equal labels on the two elbow nodes describe equal tool positions. The nodes represent distinct assemblies. A crossing of unjoined edges has no source meaning. Use the printed exact predicates near a threshold. Pixel spacing only lays out the labels.

## Supported inputs

| Native representation | What the compiler derives | Conditions |
| --- | --- | --- |
| Two unit-circle equations and scaled absolute horizontal and vertical tool excursions | Direct or relative joint coordinates, variable order, rational link lengths and scales, branches, exact switching rule and lifts | Positive lengths with $\lvert L_1-L_2\rvert<1<L_1+L_2$. Marks must be nonsingular with tool at $(x,0)$ and $1\le x<L_1+L_2$. [Direct](examples/arm_unit_direct.json) · [Relative](examples/arm_unit_relative.json) · [Changed lengths](examples/arm_changed_lengths.json) |
| Finite union of closed segments in setting coordinates followed by the two readings | Intersections, overlapping pieces, subdivisions at marked settings, affine motions and clipped intervals | `graph_segments` specifies each pair of endpoints, `dimension` counts the setting coordinates and `selected_settings` supplies marks. Readings must agree on overlaps. Rational endpoints or the explicitly algebraic variant are supported. [Separated routes](examples/separated.source.json) · [Joined routes](examples/joined.source.json) |
| Rational polynomial clauses in the ordered variables `z,w,a,b,c,d,k`, with two reading laws per clause | Fixed-layout unit arms, affine segments, crossings, actual attachment assemblies and transfers through them | The native grammar requires $k^2=3,k\ge0$ in each clause. Segment readings are affine and nonnegative. Unit arms lie at distinct fixed layout coordinates. Attachments and arm marks must be at tool $(1,0)$. Intersections between a segment and an arm at the same fixed layout are outside the supported transverse grammar. [Opposite attachments](examples/hybrid_opposite.source.json) · [Matching attachments](examples/hybrid_same.source.json) |

Numbers can be integers, exact fractions, real radicals or isolated real algebraic numbers. The public limit encoding uses coefficients in ascending order, for example `{"polynomial":[-7,0,4],"isolating_interval":[1,"3/2"]}` for $\sqrt7/2$. Query the joined and separated route models from `L` to `R` at $(1/2,1/2)$ to see a switch at a shared setting change the answer. The opposite-attachment hybrid needs $t=\sqrt7/6$ for its shorter route at $s=1/2$. Matching the attachments permits the same transfer at $t=0$.

## What justifies the diagram

Cut each closed source piece by both reading limits. Its connected components are compact and semialgebraically path connected. Join components from different pieces only when they share an actual setting. A chain of intersections gives a continuous route by joining consecutive intersection witnesses inside each component. Distinct graph components are finite disjoint unions of compact sets and therefore separate the legal settings. This also accounts for a legal interval whose original endpoints both exceed a limit.

For fixed interface settings, a component can be replaced in all contexts attached there if it preserves interface legality and which pairs can be joined at each budget. A changed pair is detectable by attaching two terminals. An exact symbolic planner that keeps the same local relations can match these decisions and witnesses. One fixed threshold pair per edge on a finite graph can generate only a finite union of upper rectangles. The equal-link arm has a continuum of incomparable first-contact pairs, so that display class requires a richer guard to answer exactly.

The general finite construction uses compatible semialgebraic triviality, component computations and source paths. The executable covers the three grammars above. An unsupported source receives `unsupported` with exit code 2. The query rereads the retained design, evaluates algebraic signs, traverses its feasible links and emits the witness. The checker rereads the source. A stage separation partitions every clipped segment. A hybrid separation also labels the entire legal arm or its two determinant signs. Endpoints, path formulas and handoffs use exact arithmetic. Source recognition and algebraic arithmetic are shared between producer and checker. No general tractability or reader-performance guarantee is known. [Theorem, costs and original figures](../../../archive/docs/research/responses/incorporated/bundle-b5f85c1/Q140/Q140-resolution.md) · [Mathematical review](../../../archive/docs/research/addressed/Q140.md)
