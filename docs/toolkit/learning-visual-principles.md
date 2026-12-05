# Carry a visual insight into a different problem

Two design decisions arise here. A designer can use a donor figure to invent a depiction of a different subject. A designer can also construct a figure so that a reader has a way to reason later, after the figure is gone. Evidence about the first decision does not establish what a person retained from the second.

## Adapt a donor's treatment of boundary contact

Suppose the question is which subsets of four native predicates can hold together. The predicates could be algebraic equations, exclusions, or any other conditions with attainable witnesses. Check every triple and then all four. If each triple has a witness and the four together have none, the witness for the triple omitting condition i necessarily falsifies i. There are four distinct witness profiles. These five native checks give a designer a way to recognize the case before choosing a picture.

A worked drawing of lower and upper bounds supplies two possible interpretations of touching endpoints. If contact counts, use three filled triangles meeting inside a larger triangle, with the fourth condition drawn as its perimeter. Each triple shares a point and the four have no common point. If equality is insufficient, draw four half-square triangles. Each triple shares a segment while the four share only the center. Positive-dimensional common intersection now licenses a native witness. The reference point for the omitted condition identifies the corresponding triple witness. Subsets use any omitted index. This correspondence gives a valid assignment for a feasible selection; it promises no parametrization of *all* solutions. [Closed-contact construction](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q185/runs/donor/submissions/candidate2_v0.svg) · [Strict-contact figure with separated outlines](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q185/presentation/strict_triangle_reader_guide.png)

The submitted constructor accepts finite formulas with up to four integer variables, sixteen assignments and four named predicates for this family. The [native format](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q185/interface.md) gives the available comparisons, arithmetic and Boolean connectives. From the repository root:

```sh
study=archive/docs/research/responses/incorporated/bundle-24f22dd/Q185
python3 "$study/derived_family.py" "$study/target/public/primary.json" --law closed --out /tmp/closed-contact
python3 "$study/derived_family.py" "$study/target/public/primary.json" --law strict --out /tmp/strict-contact
```

Open the resulting `scene.svg` and find the witness assignments in `native_certificate.json`. For another native use, choose one value from 2, 3, 5 and 7, with one predicate excluding each value. The omitted exclusion gives a surviving native choice. Admit 11 as a possible value and all four exclusions have a joint witness. Both constructions then correctly refuse the four-way obstruction.

The broader design experiment used a learned proposer with a supplied rational planar vocabulary and a finite language of readings. It produced the pictures without being given the triangular family or a geometric dictionary for the target. The deterministic constructor above implements a consequence identified from the resulting figures. A direct design without the donor also solved the native task using four concave polygons. The donor-sensitive result is which *visible condition* licenses a native witness. Claims about reliable invention on other inputs require further evidence. [Design method, comparisons and figures](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q185/Q185-resolution-02.md)

## Show a principle someone could reconstruct after the figure is gone

Start with simultaneous variables, finite possible values, and exact pairwise requirements. Check the allowed pairs in each requirement. If each value at either end has exactly one allowed partner, the pairs give a bijection and support both forward and backward propagation. Give each pair (variable, value) one dot shared by all the requirements that mention it. Connect two dots when their values correspond under a requirement. A path now carries a proposed value from one constraint into another. Crossing two strokes away from a dot adds no requirement.

Choose a root variable in a connected group. A proposed root value works exactly when every route gives the same value for each variable and respects all its prescribed values. Equivalently, its reachable set of dots meets each variable in one dot and contains the correct pinned values. Every assignment arises from one such root choice. In a two-value system an odd number of exchanges around a loop changes either starting value and excludes both. For larger finite state sets, different loops can exclude *different* root values. Distinct simultaneous variables remain distinct even if they describe the same device at different times.

To construct a figure for your own unpinned tables, give the [generator](../../tools/reference_figures/constraint_trace.py) the native variable domains and the allowed pairs in each named requirement. The [sample input](../../tools/reference_figures/constraint_trace.json) has two constraints between A and B and two between A and C.

```sh
python3 tools/reference_figures/constraint_trace.py tools/reference_figures/constraint_trace.json /tmp/constraint-trace.svg
```

The first pair of constraints rules out root values 0 and 1. The second rules out 2 and 3. Either pair on its own admits assignments, yet together they admit none. Change the fourth requirement to exchange 1 and 2 and fix 0 and 3. Now the shared value 3 works in all three variables. The output carries the implications and leaves the conclusion to the reader. Splitting a shared variable/value into separately drawn copies preserves the written names but can remove the contradiction available by tracing alone. A reader allowed to match names across copies can recover that missing operation. Long arcs and crowded views may make a correct diagram expensive to trace.

For a complete binary encounter, show the [teaching figure](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q192/Q192-figure.svg) with its legend, prompts and consolidation. Then remove them and supply the [native problems without the answer](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q192/Q192-transfer-tasks.md). Check a proposed allocation or a conflicting native route. The proof shows what can be reconstructed **if** the reader retains the local propagation rule and the identity of a simultaneous variable. The study materials specify equivalent verbal, worked-example and immediate-answer treatments. Actual retention and relative teaching effectiveness are unmeasured. [Mathematics and answer key](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q192/Q192-resolved.md) · [Comparison conditions](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q192/Q192-baselines.md)
