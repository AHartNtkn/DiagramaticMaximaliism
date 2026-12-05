# Deriving a visual proof from a claim

To distinguish demonstrations and compose them, [derive which proof invocations a figure must keep](../toolkit/proof-identity-and-inference.md#which-proof-did-the-author-give). To show why a claim follows, [derive what a visible operation preserves, resets or returns to](../toolkit/proof-identity-and-inference.md#what-does-the-figure-allow-the-reader-to-infer).

A picture can establish a claim by the way its parts fit, by an invariant under motion, by containment, by a correspondence, or by another inference the subject supports. A static picture can carry the entire argument. The claim may concern numbers, sets, or some other subject whose objects admit a geometric interpretation.

Start with the hypotheses and conclusion. Give each relevant part of the picture its mathematical meaning. Identify the inference a reader can make from the geometry and the assumptions licensing it. Show why an arbitrary admissible instance has the advertised configuration, including the cases where pieces vanish or a chosen orientation changes. If a picture represents only one case, specify how the other cases are covered. An author can use this account to check an existing picture. Generating a picture from the claim also requires finding the configuration, the correspondence or the invariant that carries the argument.

## What did the designer have to invent?

For rational records with linear constraints on their difference and hidden auxiliary variables, projection can determine which directions to draw. A facet of the projected feasible region supplies an endpoint comparison a reader needs. Opposite facets can share one ruler. Removing a constraint can eliminate that ruler altogether. This proves minimum channel count for a full-dimensional region in the stated affine point-and-interval language. The engine supplies the language. An index storing the same endpoint keys can justify the same decisions symbolically. [Inspect a generated ruler and its evidence](../../tools/engines/spatial_readings/README.md)

For each construction, distinguish the mathematical input, the feature the construction derives, and the geometric observation a reader is entitled to use. In the mean inequalities below, exchange of inputs singles out two linear directions and the equations determine the locus. Someone still chose to plot these quantities in a Euclidean plane. In the finite implication construction, the table determines which objects must lie together and whether a square can carry the requested evidence. Someone still proposed using containment of faces to express implication. Both are usable generators within their stated conventions. [Implication figures](implication-geometry.md) · [Signed incidence for two separately supplied inputs](separate-inputs.md)

For a discovery brief, withhold the proposed visual method from the input. Require the generator to explain how it arrived at the auxiliary construction, which laws the geometry absorbs, *and* what licenses the reader’s inference. Try the same mechanism on another subject and on a changed claim. Independently checking a solution and drawing a sign plot of its answer leaves genuine geometric discovery open. For a supported claim the toolkit can search a supplied construction language or check a proposed figure. Which primitives to permit and which observation constitutes a proof are still substantive design decisions. [Proof methods by input](../methods.md#make-an-inference-visible) · [Framework](../framework.md)

## Recover a spatial test from a scalar law

Suppose the judgment is whether a rational quadratic expression vanishes. Allow the loader to put points in the plane by affine functions of the input. Each elementary reading can inspect three identified points. Require a degree-at-most-two scalar reading that survives translating the points and applying horizontal or vertical shears, and that vanishes when the points coincide. In displacement coordinates $U,V$ from the first point, the permitted readings are scalar multiples of the determinant $D(U,V)=U_xV_y-U_yV_x$. Thus a choice about which changes of a picture should preserve its meaning yields signed double area as a measurement. The policy supplies the plane, the symmetries, the degree and arity bounds, a bounded palette for affine coordinates, and an additive reader.

The same search chooses different placements and readings for these two judgments.

| Source judgment | What to draw from the input | What the reader can recover |
| --- | --- | --- |
| $xy=z$ | Plot the origin and the points $U=(x,1)$ and $V=(z,y)$. | Collinearity means $V=yU$. The line through the origin and $U$ also gives the product at another height $t$, at its point $(xt,t)$. |
| $x^2+y^2+z^2=1$ | In two panels use displacement pairs $((x,1),(1,x))$ and $((y,z),(-z,y))$. | Their signed double areas are $x^2-1$ and $y^2+z^2$. Reverse the first triangle and compare the signed areas. The reader can also recover $x^2$ from the first reading alone. |

For instance, $(2/3,1/3,2/3)$ and $(6/7,2/7,3/7)$ both lie on the sphere. Only the second satisfies $x^2>1/2$. The first panel lets the reader answer that additional question. For the three-dimensional sphere, any fixed affine placement with only finitely many Boolean tests of coordinate order, equality, orientation and segment intersection loses the ability to decide sphere membership on all inputs. Changing the sign of the $z^2$ term produces a law that *does* admit a single collinearity reading. The optimum here counts measurements that exactly reproduce the given scalar expression. A different expression with the same zero set can have a cheaper decision test. [Generate the placements and inspect the recovered measurements](../../tools/engines/quadratic_spatial_warrants/README.md)

## How an auxiliary figure can emerge from the claim

Start with two positive real quantities a,b and the task of explaining why their geometric mean h=√(ab) cannot exceed their arithmetic mean m=(a+b)/2. Exchanging the inputs preserves both quantities. On linear coordinates the exchange has two eigendirections: the sum is fixed and the difference changes sign. Choose d=(a−b)/2, so a=m+d and b=m−d. Substitution gives h²=m²−d². This already gives one reading: the shortfall in **squared** means is exactly d², and it vanishes precisely when the inputs coincide.

There is also a way to generate a figure. Hold m fixed and draw the attainable pairs (d,h) in orthogonal coordinates with the same length scale. Their locus satisfies d²+h²=m² with h>0. Conversely each point on that upper semicircle away from its two endpoints gives the positive inputs m+d and m−d. The vertical coordinate cannot exceed the radius, and it attains it exactly above the center. The semicircle, its two missing endpoints and the equality case all come from the equations. The plane, the common scale and the assignment of h to vertical position are display choices.

Apply the same substitutions and plotting rule to h²=(a²+b²)/2. They give h²=m²+d². For fixed m the locus is a portion of a hyperbola, and h is **at least** m. More generally, setting $A = 2\alpha + \beta$, $B = 2\alpha - \beta$, $C = A + B = 4\alpha$, the two-parameter family $h^2 = \alpha(a^2+b^2) + \beta ab$ becomes $h^2 = Am^2 + Bd^2$ on $t = d^2/m^2 \in [0, 1)$. It is everywhere real on $a, b > 0$ iff $A \ge 0$ and $C \ge 0$; $h \le m$ everywhere iff $0 \le A, C \le 1$; and $h \ge m$ everywhere iff $A, C \ge 1$. At fixed $m$, the conic is an ellipse ($B < 0, A > 0$; circle iff $B = -1$), hyperbola ($B > 0, A \ne 0$), or degenerate—there is **no nondegenerate parabola** in fixed-$m$ slices because $B = 0$ makes the conic matrix singular. In the asymmetric weighted extension $h^2 = wa^2 + (1-w)b^2$ versus $M = wa + (1-w)b$ ($0 < w < 1$), exact expansion gives $h^2 - M^2 = w(1-w)(a-b)^2 \ge 0$ on open bounds $-M/(1-w) < a-b < M/w$, breaking exchange symmetry whenever $w \ne 1/2$. [Conic classification, weighted means and probability-simplex examples](../../archive/docs/research/addressed/Q57.md)

## Proofs with a prescribed interpretation

**Generating cuts from the area expressions.** Let each side of an identity be a sum of rectangle areas, with each side length a nonempty sum of independent positive length variables, allowing repetitions. Starting just with these expressions, cut each rectangle at the cumulative summand lengths horizontally and vertically. Each tile now has side lengths xᵢ and xⱼ. Group tiles by the unordered pair of variable names, allowing a quarter turn. The area polynomials agree on all positive values exactly when their coefficients agree, so each group on the left has as many tiles as its group on the right. Pair them and give corresponding tiles the same mark. This constructs a visual proof of every identity in this fragment. Identities that depend on additional relations among the lengths may require different cuts. For a general semialgebraic family of polygons, a dissection for each instance alone gives no uniform bound on the number of pieces. [Area proof synthesis](../../archive/docs/research/archive/Q48-request-01.md) · [Evaluating the resulting picture](diagram-quality.md)

**A family whose figures grow with the input.** Start with an n-by-n array. Group each cell (i,j) by k=max(i,j). Group k is exactly the new border when a (k−1)-square grows to a k-square. Its two arms give k and k−1 cells once the corner is assigned to the first arm. Every cell occurs in exactly one border, proving that the first n positive odd numbers sum to n². The border rule is constant in size while the number of visible cells grows. For other counting identities, specify both sets of objects and which pairs the claim permits. A uniform rule must pair every object exactly once on each side at every size. [Bijective proof synthesis](../../archive/docs/research/archive/Q49-request-01.md)

**A picture can also prove an inequality in one configuration.** For a,b>0 split a diameter into lengths a and b. Erect the perpendicular at the split to meet the semicircle. The right triangles on the two sides are similar by the inscribed right-angle theorem and equality of the corresponding acute angles. Their side ratios give the altitude h the property h²=ab. Its vertical extent is at most the radius (a+b)/2, with equality precisely at the midpoint. Thus the picture proves the arithmetic–geometric mean inequality, including its equality condition. Selecting the semicircle and the altitude is part of discovering this proof.

**When a proof diagram varies.** A symmetric construction may determine an unoriented line and its two unit ends. Suppose a caption should distinguish the nearer end, and ties are distracting. For each line one can place the caption near either end. As the line makes a half-turn and returns to its starting state, a continuously selected end changes sign. Formally, choosing an end from the line would give a section of the circle double cover, impossible because degrees would give 2d=1. A continuously placed caption that never ties would induce just such a section. A static author can choose either end; a continuous display must allow a tie, make a discontinuous choice, remember an orientation, or depict both ends symmetrically. If the proof never uses an orientation, symmetric marking preserves exactly that fact. [Continuous selections and covering spaces](../../archive/docs/research/addressed/dragging.md)

## Explain an identity by following a counted item

A count proof can promise more than equal totals. Ask the reader to select one item in either construction, recover its partner, and follow that partner when two labels merge. Check the pairing against that change on actual items. For example, suppose a red or blue triple of distinct labels collapses to two labels, one repeated and one single. One construction puts the repeated label first for both colours. Another does so for red and puts it second for blue. The same ordered pair in the first construction would have to translate in two conflicting ways. The two colours have to remain meaningful in this test. Counting each frame and checking every permutation of its labels both miss the conflict. Reversing both colours together permits a uniform reversal of the pair. This shows the designer when a reversible proof figure exists and when the selection needs additional visible information. [Construct and check pairings against mergers](../../tools/engines/natural_correspondences/README.md)

## Carry a proof into a different subject

Suppose two complete assignments each choose exactly one item at a given site. If they choose different items there, dropping the first item forces the second to take its place. The two choices must switch together. Following such equalities across sites can identify a whole region. On a bijection, the equalities come from using every input and output once. On an exact cover, they come from covering every site once. The same visible step works in both subjects after the marks have been interpreted in the new laws.

An equality along a path of marks warrants propagating a choice. Flipping the entire group freely also requires every remaining law to permit it. With two outward and two return channels, an outward channel can be selected with either return channel. Selecting just the outward channel violates balance. Thus a proof of independence can fail at its final step even though some intermediate equalities survive. The [proof-transfer construction](../../tools/engines/proof_transfer/README.md) separates those conclusions and lets the reader check the resulting object against the original laws.

## Does the construction establish the claim?

A picture drawn using the answer can have the same coordinates as one computed from the premises. Checking the picture at those coordinates cannot distinguish the two derivations. Specify the allowed premise-only constructors, allowable geometric readings and the inference from those readings to the conclusion. A construction may pass a syntactic participation check even if its geometric measurement cancels algebraically. [Visual-proof auditing](../../tools/engines/free_visual_proofs/README.md) · [Proofs and limits](../../archive/docs/research/addressed/Q99.md)

Check the domain where each step is defined. Testing $(t^2-2)^2>0$ on open intervals misses the counterexamples at $t=\pm\sqrt{2}$. For a multistep construction, retain each denominator and radicand condition at the step where it arises. The planar search includes affine, incidence, metric and quadratic primitives. For example, adding projection permits a shorter construction of a perpendicular foot. Failure within a given depth and constructor list excludes only that class. An algebraic obstruction can say more: starting from rational coordinates, repeated rational and quadratic steps cannot construct $\sqrt[3]{2}$. [Boundary tests](../../archive/docs/research/addressed/Q102.md) · [Planar construction and separation theorems](../../archive/docs/research/addressed/Q104.md)

## When a proof needs cases or another dimension

If one construction has a pole, try a family of constructions that covers the domain, including the pole. Require the guard that selects each one to be decidable from the premises, check its construction on the whole branch, and prove that some branch covers every legal input. Record the ambient axioms used by each branch if the lesson depends on them. [Guarded covers and supports](../../archive/docs/research/addressed/Q107.md)

If the quadratic term $x^2+y^2$ recurs, introduce a spatial point with $z=x^2+y^2$. A circle equation in the plane then cuts out a plane in the lifted coordinates. The supplied paraboloid rule makes the reduction discoverable for the supported claims. For Desargues’s theorem, a supplied spatial proof graph can be audited against the additional incidence assumptions. A non-Desarguesian plane witnesses why those assumptions matter. Raising dimension alone still leaves the rational/quadratic degree obstruction in place. [Constructing lifts and checking supplied proofs](../../tools/engines/guarded_3d_proofs/README.md) · [Separation and countermodel](../../archive/docs/research/addressed/Q107.md)

## Follow a proof through a change of chart

For a bounded rational polynomial subject, the root-coordinate construction derives an atlas and a sign proof from the model, window, task and permitted edits. On the curve $y^2=(x^2-1)^2$, following a single point through a sign flip can invalidate the hypothesis while the theorem stays valid. The exact proof uses root order, sign and cell coverage. The drawing supplies a schematic way to inspect that evidence. [Worked construction and replay](root-coordinate-proofs.md)

## Runnable proof auditing, synthesis & interactive workbenches

Run exact premise-driven proof auditing, multi-step planar synthesis, guarded/3D synthesis, and interactive DAG HTML/SVG compilation via [`tools/dm.py`](../../tools/dm.py):

```sh
python3 tools/dm.py audit tools/examples/metric_positivity_proof.json
python3 tools/dm.py audit tools/engines/multistep_visual_proofs/evidence/probes/01-projection-depth2.json
python3 tools/dm.py audit tools/engines/guarded_3d_proofs/evidence/reciprocal_guarded.request.json
python3 tools/dm.py build tools/engines/multistep_visual_proofs/evidence/probes/01-projection-depth2.json -o /tmp/dm-proof-workbench.html
```

[Conceptual framework](../framework.md) · [Mathematical methods](../methods.md) · [Judging diagram quality](diagram-quality.md)

## When a finite running summary loses the reason

Start with an empty two-kind inventory. Each legal production adds $(2,2)$, $(1,2)$ or $(2,3)$. The second count minus the first never decreases. If the final counts agree, every step must have preserved that difference, so only the first production could have occurred. Precisely the even diagonal inventories are reachable. The same argument at difference one leaves exactly one of the last two productions, giving every $(k,k+1)$ for $k\ge1$.

Suppose a drawing has finitely many states, supports adding each individual piece by a fixed deterministic update, and must distinguish every odd diagonal target from every reachable inventory using its final state alone. It cannot do so. Repeatedly applying the update for a piece of the second kind eventually cycles. Finiteness gives a common positive period $p$ and a common threshold for all starting drawing states. For any sufficiently large odd $j$, load $j$ pieces of the first kind. Loading $j$ or $j+p$ pieces of the second kind now ends at the same drawing state. Yet $(j,j+p)$ is reachable. Use $p$ difference-one productions, taking zero or one copies of $(2,3)$ so their total first count has the parity of $j$. Fill the remaining even difference in the first count with copies of $(2,2)$. The resulting collision excludes every finite summary under this reading contract. An unbounded difference mark, or a separately justified restriction to the equal-count boundary followed by a parity mark, exposes the missing proof.

## How many distinctions does a count proof need?

Suppose a movable marker enables a production of three pieces at one site and four at another. It can travel between the sites and return without using any pieces. The possible increases are exactly $3i+4j$ for nonnegative integers $i,j$. A reader can justify an entire tail from the three reachable increases 6, 7 and 8: adding three repeats each case. The remaining gaps are 1, 2 and 5. A positive reading also gives a construction: route the marker to each producer used, repeat its rule the indicated number of times, then return it.

Suppose the diagram must let the reader increase a *proposed target* by one and ask the same question again. Two counts can share a mark precisely when adding any further nonnegative number gives the same membership answer at both. In this example all counts from 6 onward may share a mark. Any two earlier counts $i<j$ with $i<6$ can be separated by adding $5-i$: the first becomes the last gap, and the second is at least 6. Seven marks suffice and seven are necessary in this deterministic model. The unit increment edits the proposed target. It need not be an available production. A preprocessed symbolic reader can use exactly the same distinctions.

A compiler can derive the marker components and allowed increases from multiset rules, before an initial inventory or target is chosen. It also handles a rank-two family of planar productions. It uses integer labels, directed incidence and repeatable operations as its proof medium. An unrecognized set of rules can leave the answer inconclusive. [Construct the proof panels and replay the supporting rules](../../tools/engines/construction_proofs/README.md)

## Construct a moving proof from pairwise laws

Suppose positive words have one defining equation for each pair of distinct generators. Each equation either commutes the pair, as in `ab = ba`, or exchanges an alternating triple, as in `aba = bab`. Can each generator be drawn as a single positive crossing of adjacent strands, so that two drawings deform into one another with fixed ends exactly when their words are equal?

Join two generator names whenever their equation exchanges a triple. The required drawing exists precisely when the resulting graph consists of disjoint paths, counting isolated names as paths. List the names along each path and assign them consecutive crossing positions. Leave one unused crossing position between paths. With *k* names on *c* paths the result uses *k + c* strands, the minimum. The source equations determine which crossings must share a strand. The method takes as given that strands have depth, keep their boundary pins fixed, and cross in a specified positive direction.

Open the [standalone strand designer](../../tools/strand_figures/designer.html) locally. In **Generate the convention**, enter the three lines below and choose **Construct strand assignment**. A 2 denotes commutation and a 3 the triple equation.

```text
a b 3
a c 2
b c 3
```

Four strands suffice. Follow the exchange of `aba` with `bab` in the moving figure. Individual strands persist and stay separated in depth while three projected crossing events change order. Reading crossing positions before and after the move recovers the native equation. The two-letter words `ab` and `ba` still reach different boundary permutations. Change the second line to `a c 3` and retry. Each of the three pairs would now have to occupy neighboring crossing positions, which is impossible on an ordered row. A different physical convention can still serve that subject. [Geometric proof and exact scope](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q182/Q182-resolution.md)
