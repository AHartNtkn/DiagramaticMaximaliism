# Build a proof figure or give spatial marks a native meaning

## Assemble a visible proof

Start with two proposed pieces of evidence and a native condition on their join. For evidence given as lists of vertices, merge the shared endpoint and evaluate the condition on that candidate. Clauses already checked inside either piece can be removed from the join test. For a walk, checking adjacency leaves only endpoint agreement. For a simple path, every vertex on the left before the seam must also differ from every vertex on the right after it. Draw those vertices and highlight the pair that prevents a join. A protected waypoint must survive in the returned native list.

Download and open the [editable proof figure](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q173/q173_lab.html) locally. On the graph tab try joining `s a b` to `b a t` with waypoint `b`. The vertex `a` appears on both sides. Choose **Add bt and use Q = b,t** to produce the accepted proof `s a b t`. Change the vertex names, edges and selected pieces to build another figure. The layout shows the order of the pieces, their shared endpoint and the rejected or accepted join.

The inequality tab starts with ordered premises and nonnegative rational weights. A weighted proof can use an intermediate inequality. Substituting its coefficient and bound equations derives a new weight on each original premise and a slack. Set the multiplier on the intermediate to `3/2`, then choose the control that sets the downstream target from its weights. The figure traces the contribution of each original premise. The native proof has weights `(3/2, 3, 1)` and slack `5/2`; it proves `x/2 + 3y ≤ 37/2`. Both this depiction and native symbolic substitution use the same arithmetic. The branching wires and labeled trace are display conventions; the coefficients and admissibility conditions come from the chosen proof semantics. [Contracts and proofs](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q173/Q173-resolution.md)

## Draw containment and quantity on the same figure

Suppose each native object has a rational quantity, and the subject specifies which objects precede which. Draw one region for each object. Require the regions to reflect the order by containment, to have exactly the specified areas, and to show every non-inclusion by a part of positive area. This use is possible precisely when proper inclusion increases area strictly and any zero-area object is least. For an all-positive antichain, the areas can even be equal.

The [example figure](order-areas.svg) shows two independent stages, `checked` and `approved`, each containing `draft` and each contained in `published`. To generate it from the [native input](../../tools/reference_figures/order_areas.json), run from the repository root:

```sh
python3 tools/reference_figures/order_areas.py tools/reference_figures/order_areas.json /tmp/order-areas.svg
```

Open the SVG. Each panel uses the same coordinates and area unit. The green cell contributed by `checked` reappears in `published` and is absent in `approved`. Its counterpart witnesses the reverse non-inclusion. Both intermediate regions have area 5/4. The generator derives the cell size from the input and chooses the length of each blue strip so that the total area is exact. Hover over a rectangle to see its rational endpoints.

Edit the `areas` mapping and the `below` pairs to draw another subject. A listed pair means strict precedence; the generator computes transitive consequences. Setting the example's area of `published` to 5/4 prevents a positive-area difference from either immediate predecessor. The program identifies one such pair. The construction allows disconnected regions, freely located on a common plane. Intersection, union and complement require additional laws if they are intended readings. Tiny positive cells may be too small to resolve at a given zoom; the SVG includes exact rectangle coordinates and makes no human acuity claim. [Generator](../../tools/reference_figures/order_areas.py) · [Construction and scope](../../archive/docs/research/addressed/Q174.md)

## Choose a projective reference

Two displayed endpoints designate a projective line interval but leave an affine midpoint undetermined. If the native source identifies the affine chart's point at infinity and lets the reader locate it, the harmonic conjugate of this reference with respect to the endpoints is the desired midpoint. Auxiliary intersections give a straightedge construction when its nondegeneracy conditions hold. Under a change of projective chart the reference travels with the endpoints. The resulting point can lie away from the screen midpoint. A cross-ratio reading of four named points needs no additional infinity. Source access, construction of the point and numerical measurement each require their own operations. [Illustrated comparison](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q174/Q174-figures.png) · [Native construction and projective formulas](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q174/Q174-resolution.md)
