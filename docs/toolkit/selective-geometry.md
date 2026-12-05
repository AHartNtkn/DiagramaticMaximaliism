# Choose which quantity a drawn length measures

Suppose a mathematical model assigns positions in the plane and a cost to displacements. A reader wants to compare two costs by looking at segments. In the original coordinates a short displacement can cost more than a long one. When cost is a positive-definite quadratic form, the requirement that length order agree with cost order determines a drawing metric. The same named points can also be drawn at their original proportions. A reader switching between the two needs to know which comparisons survive.

## Compare two segments

The [example source](../../tools/selective_geometry/example.json) has displacement cost $16x^2+y^2$. Run this command from the repository root with Python 3.10 or newer, using a fresh output directory.

```sh
python3 tools/selective_geometry/draw.py tools/selective_geometry/example.json --output /tmp/displacement-views --select O A O D
```

Open `viewer.html` and choose **O → A** and **O → D** in the menus. The native displacements are (1,0) and (0,2). Their costs are 16 and 4. In the cost drawing the first segment is twice as long as the second. In the native drawing the first is half as long. The readout reports the reversal for this selection. Switch to **Native geometry** to see the same two segments at their native scale. Then select **O → A** and **O → B**. Their costs coincide at 16 although their native lengths are 1 and 4.

The rectangle's equal costs already force its distortion within the affine drawing class. Equal drawn lengths for OA and OB require the horizontal squared-length coefficient to be sixteen times the vertical one. Equal cost for its two diagonals forces the mixed coefficient to vanish. Thus no rotation, translation or uniform rescaling of the native rectangle can make all these comparisons work by plain segment lengths.

## Change the law, use or available resolution

Supply a symmetric rational 2×2 cost matrix, named rational points, and the available canvas dimensions, padding and endpoint error. For a matrix with rows $(a,b)$ and $(b,c)$, let $d=c-b^2/a$. If $a>0$ and $d>0$, draw coordinates $(\sqrt a(x+by/a),\sqrt d\,y)$. Squared drawn length now measures the declared cost up to a common scale. Over the entire displacement plane, preserving cost equalities and inequalities forces the squared-length form to be proportional to the cost form. A finite collection of segments can impose fewer conditions. The output records which equalities in that collection constrain the metric.

The cost diagram can preserve one pair's native length ordering while changing its ratio. Pick two segments to test their order and ratio separately against their exact native vectors. The geometry supports a strict comparison when the certified gap in depicted lengths exceeds four times the endpoint error allowance and rendering accuracy fits the budget. For a finite list of costs, a sufficiently large minimum gap can also warrant equality classification. Where clearance fails, use the exact values next to the selection. Physical guarantees assume the stated scale and error allowance; they establish no human speed or acuity claim.

For ordinary native length as the use, select the native view. Replacing the source cost matrix by the identity makes both views agree. A positive-semidefinite singular matrix collapses a kernel direction. If named point identity matters there, a selector is needed. A matrix admitting negative cost has a displacement that rules out unsigned squared length. In these two cases the command returns the kernel or witness in `certificate.json`. The construction presupposes an affine plane and comparison by length; it does not choose that graphical operation for an arbitrary new subject. [Worked figures and proofs](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q195/Q195-resolution.md)

## Find the same state under two readings

Suppose the selection is a point of a plane and the reader needs its values under two strictly convex quadratic laws. Constancy of the first law alone generally leaves a whole ellipse of possible states. Drawing the two laws independently can conceal which readings belong to **one** state. Complete the square in each law. Proportional quadratic parts give a shared metric in which the two level sets are circles, possibly with different centers. Nonproportional laws with a common center can instead use simultaneous diagonalization and signed squares of the two coordinates. In that chart a straight chord generally fails to represent a native linear blend. If neither condition holds, the native conic overlay retains the common selection and straight native blends. These are constructive alternatives under a supplied planar selection and reader model. None establishes a perceptual advantage over exact text.

The [two-distance source](examples/joint-distances.json) gives the laws, two named positions, and display resources. With Python and SymPy, run from the repository root:

```sh
study=archive/docs/research/responses/incorporated/bundle-7d371e0/Q195
python3 "$study/compile.py" docs/toolkit/examples/joint-distances.json --output /tmp/joint-distances.json
python3 "$study/render.py" /tmp/joint-distances.json --output /tmp/joint-figure --name selection --values 5 10
```

Open `/tmp/joint-figure/selection.html`. A reading of 5 puts the selection on the circle of squared radius 5 around (0,0). A reading of 10 under the second law puts it on a circle of the same radius around (4,0). Read both intersections, (2,1) and (2,−1). Re-render with `--values 4 8` to make the circles touch at a single state. With `--values 1 2` each reading is attainable alone but the two circles miss. Adding `--halfplane 0 -1 0` to the render command selects (2,1), provided the source independently establishes that the second coordinate is positive. The ambiguity cannot be removed by drawing one of the two intersections more prominently.

In the signed-square case, retain the native coordinate when switching between a joint view and a native view, and evaluate native interpolation before mapping it to the chart. The worked blend and conic examples give controls for the extra cost of recovering native evidence, including shared cursors, a straight native segment, separate level-set views and exact results. [Blend and alternative figures](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q195/figures/joint-blend.html) · [Conic selection](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q195/figures/independent-third.html)
