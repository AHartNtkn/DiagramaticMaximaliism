# Using the offline explorer

Open `explorer.html` in a JavaScript-enabled browser with BigInt support. All controls work offline from a local file. The first script is the arithmetic in `field.js`, embedded verbatim. The second script computes the displayed certificates.

## World controls

| World | Choices | Exact checks in the page |
|---|---|---|
| Spectrahedra | Rational singleton, Q86 irrational ray, cubic singleton | Reconstruction of the matrix from a unit lower triangular factor and diagonal pivots; signs of all pivots; Q86 kernel and squared Frobenius norm |
| Metric dimension | 3–4–5, two equilateral triangles, regular tetrahedron | Every pairwise squared Euclidean distance, using the coordinates for the selected rational or algebraic realization |
| Incidence and polygons | Perles's nine points; regular pentagon and heptagon | All 84 projective determinants, including the 12 collinear triples on nine maximal lines; polygon closure, pairwise distinctness, side equality, and exact rotation/reflection relations |

Use **Coordinate field** to see the rational obstruction or rational witness. The **Polygon coordinates** menu switches between the declared oblique metric and ordinary Cartesian coordinates. For Perles, the determinant menu highlights the selected triple and gives its exact determinant in the submitted homogeneous coordinates. The drawing uses a separate affine chart. Coordinates and metric relations in the text use exact arithmetic. Drawings use floating-point screen positions.

The Q86 matrix has an LDLᵀ factorization without permutation in the page. The generic Python engine can select another permutation yielding the same inertia and kernel subspace. The browser's PSD check is specialized to these positive semidefinite fixtures. The isolated Python checker verifies the general pivoted 1×1/2×2 certificates in the archive.

## Arithmetic controls

Select a generator and supply the coefficients of two polynomials, in ascending powers. For example, select √2 and supply `-665857,470832` and `0,1`; the first polynomial has negative sign. Input accepts integers and fractions with a positive denominator. The displayed result lists the reduced field elements, both signs, arithmetic operations and the inverse of the first nonzero element. For zero the inverse is undefined.

**Bisect bracket** performs an exact rational bisection, retaining the half with one root of the minimal polynomial, or displays an exact rational root when the midpoint is the root. Computing a sign automatically refines the bracket until both endpoints are nonroots of the element polynomial and its Sturm variation count across the bracket is zero. A singleton bracket permits direct evaluation. Switching fields resets the bracket and both operands.

## Replay

Run from the package root.

```sh
python -I build_explorer.py --check
node tests/node_agreement.js data/agreement.json
```

This test executes the CommonJS module and the actual two script bodies from the standalone HTML file, compares both arithmetic implementations with Python-generated vectors, checks known BigInt and rational-root regressions, and dispatches DOM events for the calculator, all three worlds, the two polygon coordinate choices and determinant selections. The DOM harness checks event handlers and output text. It does not measure pixel rendering.

After editing the arithmetic source during development, run `python -I build_explorer.py` to update the first script in the HTML file. The layout and user-interface script are authored directly in the HTML file.

## Browser validation

The standalone file was opened from a local `file:` URL in Chromium 158.0.8127.0 before the source freeze. The desktop viewport was 1240 × 1000. The Q86 opening view, Perles incidence drawing, both polygon coordinate systems for each polygon, and the cubic PSD matrix were exercised. The cubic view was also checked at 360 × 800 with no horizontal overflow. An initial check for uncaught page errors missed invalid SVG matrix coordinates after a sizing change. The row-height calculation was corrected. The final Node regression checks all six conic instance/mode combinations for finite SVG attributes and exact expected cell counts. Chromium independently checked the cell counts and positive rendered bounding-box dimensions, with zero uncaught page errors. The corrected desktop Q86 and mobile cubic matrix screenshots were visually inspected. A browser is optional for automated replay; the Node test compares all 84 displayed Perles determinant values with the Python certificate in addition to the field comparisons.

The interface recomputes the named world examples directly when a control changes. It does not load auxiliary JSON files at runtime. The full machine-readable case bundle is `data/worlds.json`.
