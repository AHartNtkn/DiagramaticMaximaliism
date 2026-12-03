# Discover spatial evidence for a quadratic law

Given a rational polynomial of degree at most two, construct a planar figure from each input tuple and use the figure to decide whether the polynomial vanishes. The engine discovers a measurement from a fixed symmetry policy and chooses affine placements for the points. It can derive collinearity for one law and a comparison of signed areas for another.

## Inspect the evidence

For the law $x^2+y^2+z^2=1$, the two measured signed double areas are $x^2-1$ and $y^2+z^2$. On the row $(2/3,1/3,2/3)$ they are $-5/9$ and $5/9$. A second row, $(6/7,2/7,3/7)$, also lies on the sphere. Adding one to the first signed measurement on each row gives $4/9$ and $36/49$. Those values fall on opposite sides of $1/2$. Someone with either drawing can answer that further question about $x^2$. The original yes/no answer alone gives no way to do so.

![Two point triples have equal and opposite signed double areas on the first sphere row.](examples/sphere-witness.svg)

Run from the repository root with Python 3.10 or newer. The first two commands derive and check a rule for every tuple. The loader applies only the affine placements to the supplied rows. The last command receives the loaded point records and a row index.

```sh
python3 tools/dm.py run quadratic_spatial_warrants examples/sphere.json --output /tmp/sphere-rule.json
python3 tools/dm.py check quadratic_spatial_warrants examples/sphere.json /tmp/sphere-rule.json
d=tools/engines/quadratic_spatial_warrants
python3 "$d/scene.py" load /tmp/sphere-rule.json "$d/examples/sphere-rows.json" --radius 1 --output /tmp/sphere-scene.json
python3 "$d/scene.py" read /tmp/sphere-scene.json 1 --svg /tmp/sphere-row.svg
```

Change the minus sign in $x^2+y^2-z^2-1$ to a plus and the best number of measurements changes from one to two. For the minus sign one collinearity observation suffices. For the sphere, even an arbitrarily large *finite* set of affine-placed points, read by Boolean combinations of orientation, order, point equality and segment intersection, cannot recognize the whole positive sphere patch. Two signed magnitudes suffice. Rasterizing the points can lose exact incidence and area comparisons. The SVG is an illustration. The exact reader uses stored rational coordinates. [Sign-change input](examples/changed_sign.json) · [Multiplication input](examples/multiplication.json)

## Supply a law and instances

Give a JSON object with an arbitrary string `name`, an ordered list of distinct string `variables`, and an arithmetic `expr`. Use `["var", i]` for a zero-based variable, `["const", "2/3"]` for a rational literal, `["neg", a]`, or a binary `["add", a, b]`, `["sub", a, b]` or `["mul", a, b]`. Each subexpression must have syntactic degree at most two. Name changes have no mathematical effect. The default coordinate coefficient bound is one. Use `--coordinate-bound B` for a larger positive integer. Larger dimensions, coefficient sizes and bounds can make exhaustive search expensive. Pass an absolute path for a custom source when using the toolkit command.

For the offset circle $p^2+q^2=p$, the derived vectors are $(q,1-p)$ and $(p,q)$. The three points including their common origin are collinear on $(4/5,2/5)$. On $(4/5,1/5)$ the signed double area is $-3/25$. With this source use a row file containing pairs, and set the positive radius to bound the absolute value of every input coordinate. Each coordinate may be a JSON integer or exact fraction string. [Offset-circle law](examples/offset-circle.json) · [Instance rows](examples/circle-rows.json)

## What determines the visual method?

The designer or engine author supplies three labeled planar points per elementary measurement, invariance under horizontal and vertical shears, vanishing at coincidence, and a search over quadratic measurements. The unique nonzero measurement up to scale is the determinant of the two displacement vectors. The engine solves for its coefficients. It also receives a grammar for the loader and reader. Each loaded coordinate is an affine form with at most two nonzero integer coefficients inside the chosen bound. The reader adds measurements and tests for zero. The search chooses the placements, their number and the resulting rule without using the name of the law.

The construction normalizes the supplied polynomial up to rational scale and minimizes the number of measurements whose sum gives that exact normalized polynomial. Every monomial has a placement, so a finite sum always suffices in the mathematical search. The checker verifies the runtime reader, affine palette, and polynomial identity on a quadratically determining set of inputs. Certifying a minimum needs the exhaustive search or an independent lower bound. The sphere family in $d$ variables needs exactly $\lceil d/2\rceil$ measurements. Polynomials with identical real zero sets can have different minima. An exact symbolic index storing the same intermediate values can answer the same questions. The formal result makes no comparison of human learning or preference. [Argument and independent checks](../../../archive/docs/research/addressed/Q126.md)
